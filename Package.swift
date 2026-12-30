// swift-tools-version: 6.0
import PackageDescription

let package = Package(
    name: "BirdTaxonomy",
    platforms: [.macOS(.v13), .iOS(.v16)],
    products: [
        .library(name: "BirdTaxonomy", targets: ["BirdTaxonomy"])
    ],
    targets: [
        .target(
            name: "BirdTaxonomy",
            path: ".",
            exclude: [
                ".github",
                ".gitignore",
                "AGENTS.md",
                "README.md",
                "package.json",
                "js",
                "scripts",
                "test",
                "swift/Tests",
                "data/guide-extinct-species.json",
                "data/guide-regions.json",
                "data/species-iucn.json",
                "data/species-sizes.json",
                "data/species-stickers.json",
                "data/species-taxonomy.json",
                "data/species-traits.json",
            ],
            sources: ["swift/Sources/BirdTaxonomy"],
            resources: [.copy("data/species-index.json")]
        ),
        .testTarget(
            name: "BirdTaxonomyTests",
            dependencies: ["BirdTaxonomy"],
            path: "swift/Tests/BirdTaxonomyTests"
        ),
    ]
)
