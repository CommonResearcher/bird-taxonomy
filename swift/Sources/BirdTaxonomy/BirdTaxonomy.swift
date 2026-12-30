import Foundation

public struct BirdTaxonomyEntry: Sendable, Hashable, Identifiable {
    public let code: String
    public let english: String
    public let scientific: String
    public let korean: String?
    public let aliases: [String]

    public var id: String { code }
    public var displayName: String {
        let base = (korean?.isEmpty == false ? korean! : english)
        return base.replacingOccurrences(of: "/", with: "-")
    }

    public init(
        code: String,
        english: String,
        scientific: String,
        korean: String?,
        aliases: [String] = []
    ) {
        self.code = code
        self.english = english
        self.scientific = scientific
        self.korean = korean
        self.aliases = aliases
    }
}

public enum BirdTaxonomyError: Error {
    case missingResource
    case invalidData
}

public final class BirdTaxonomy: Sendable {
    public static let shared: Result<BirdTaxonomy, Error> = Result { try BirdTaxonomy() }

    public let entries: [BirdTaxonomyEntry]
    private let byCode: [String: BirdTaxonomyEntry]
    private let byNormalizedKey: [String: BirdTaxonomyEntry]
    private let byKorean: [String: BirdTaxonomyEntry]

    private static let initials = Array("ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ")

    public static func normalizeKey(_ text: String) -> String {
        let folded = text
            .precomposedStringWithCanonicalMapping
            .folding(options: [.diacriticInsensitive, .caseInsensitive], locale: nil)
            .replacingOccurrences(of: "’", with: "'")
            .replacingOccurrences(of: "‘", with: "'")
            .replacingOccurrences(of: "-", with: " ")
            .replacingOccurrences(of: "‐", with: " ")
            .replacingOccurrences(of: "‑", with: " ")
            .replacingOccurrences(of: "–", with: " ")
            .replacingOccurrences(of: "—", with: " ")
            .replacingOccurrences(of: "grey", with: "gray")
            .replacingOccurrences(of: "colour", with: "color")
            .replacingOccurrences(of: "sulphur", with: "sulfur")
        return String(folded.unicodeScalars.filter { !$0.properties.isWhitespace })
    }

    public static func koreanInitials(_ text: String) -> String {
        let scalars = text.precomposedStringWithCanonicalMapping.unicodeScalars
        var result = ""
        result.reserveCapacity(scalars.count)
        for scalar in scalars {
            if scalar.properties.isWhitespace { continue }
            let n = Int(scalar.value) - 0xAC00
            if (0..<11172).contains(n) {
                result.append(initials[n / 588])
            }
        }
        return result
    }

    public init(bundle: Bundle? = nil) throws {
        let resolvedBundle = bundle ?? .module
        let url =
            resolvedBundle.url(forResource: "species-index", withExtension: "json")
            ?? resolvedBundle.url(forResource: "species-index", withExtension: "json", subdirectory: "data")
            ?? resolvedBundle.resourceURL?.appendingPathComponent("data/species-index.json")
        guard let url, FileManager.default.fileExists(atPath: url.path) else {
            throw BirdTaxonomyError.missingResource
        }
        let data = try Data(contentsOf: url)
        let raw = try JSONDecoder().decode([String: [String]].self, from: data)

        var list: [BirdTaxonomyEntry] = []
        list.reserveCapacity(raw.count)
        var codeMap: [String: BirdTaxonomyEntry] = [:]
        codeMap.reserveCapacity(raw.count)
        var keyMap: [String: BirdTaxonomyEntry] = [:]
        var ambiguousKeys = Set<String>()
        var koreanMap: [String: BirdTaxonomyEntry] = [:]

        func insertKey(_ rawKey: String, entry: BirdTaxonomyEntry) {
            let key = Self.normalizeKey(rawKey)
            guard !key.isEmpty, !ambiguousKeys.contains(key) else { return }
            if let existing = keyMap[key], existing.code != entry.code {
                keyMap.removeValue(forKey: key)
                ambiguousKeys.insert(key)
            } else {
                keyMap[key] = entry
            }
        }

        for code in raw.keys.sorted() {
            guard let fields = raw[code], fields.count >= 2 else { continue }
            let english = fields[0]
            let scientific = fields[1]
            let rawKorean = fields.count >= 3 ? fields[2].trimmingCharacters(in: .whitespacesAndNewlines) : ""
            let korean = rawKorean.isEmpty ? nil : rawKorean
            let aliases = fields.count > 3 ? Array(fields.dropFirst(3)) : []
            let lowerCode = code.lowercased()
            let entry = BirdTaxonomyEntry(
                code: lowerCode,
                english: english,
                scientific: scientific,
                korean: korean,
                aliases: aliases
            )
            list.append(entry)
            codeMap[lowerCode] = entry
            insertKey(english, entry: entry)
            insertKey(scientific, entry: entry)
            if let korean {
                insertKey(korean, entry: entry)
                for part in korean.components(separatedBy: " / ") {
                    let clean = part.trimmingCharacters(in: .whitespacesAndNewlines)
                    if !clean.isEmpty {
                        insertKey(clean, entry: entry)
                        let koKey = Self.normalizeKey(clean)
                        if koreanMap[koKey] == nil {
                            koreanMap[koKey] = entry
                        }
                    }
                }
            }
            for alias in aliases where !alias.isEmpty {
                insertKey(alias, entry: entry)
            }
        }

        self.entries = list
        self.byCode = codeMap
        self.byNormalizedKey = keyMap
        self.byKorean = koreanMap
    }

    public func entry(forCode code: String) -> BirdTaxonomyEntry? {
        byCode[code.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()]
    }

    public func koreanName(forCode code: String) -> String? {
        entry(forCode: code)?.korean
    }

    public func koreanName(forEnglish english: String) -> String? {
        let key = Self.normalizeKey(english)
        guard !key.isEmpty else { return nil }
        return byNormalizedKey[key]?.korean
    }

    public func entry(matching query: String) -> BirdTaxonomyEntry? {
        let trimmed = query.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !trimmed.isEmpty else { return nil }
        if let hit = byCode[trimmed.lowercased()] { return hit }
        let key = Self.normalizeKey(trimmed)
        if let hit = byNormalizedKey[key] { return hit }
        return byKorean[key]
    }
}
