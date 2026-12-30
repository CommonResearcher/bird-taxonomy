import Testing
@testable import BirdTaxonomy

@Test func resolvesCanonicalSpeciesNamesAndCodes() throws {
    let taxonomy = try BirdTaxonomy.shared.get()
    #expect(taxonomy.entries.count >= 10_000)

    #expect(taxonomy.entry(forCode: "eutspa")?.korean == "참새")
    #expect(taxonomy.entry(forCode: "daujac1")?.korean == "갈까마귀")
    #expect(taxonomy.entry(forCode: "stonec7")?.korean == "검은딱새")
    #expect(taxonomy.entry(forCode: "cintit13")?.korean == "박새")
    #expect(taxonomy.entry(forCode: "categr2")?.korean == "황로")
    #expect(taxonomy.koreanName(forCode: "EUTSPA") == "참새")

    // Hyphen-insensitive English lookup
    #expect(taxonomy.koreanName(forEnglish: "American Golden Plover") == "미국검은가슴물떼새")
    #expect(taxonomy.koreanName(forEnglish: "Little Ringed Plover") == "꼬마물떼새")

    // Unified query matching
    #expect(taxonomy.entry(matching: "Coloeus dauuricus")?.code == "daujac1")
    #expect(taxonomy.entry(matching: "갈까마귀")?.code == "daujac1")

    // Korean initials
    #expect(BirdTaxonomy.koreanInitials("큰고니") == "ㅋㄱㄴ")
    #expect(BirdTaxonomy.koreanInitials("흰머리 기러기") == "ㅎㅁㄹㄱㄹㄱ")
}
