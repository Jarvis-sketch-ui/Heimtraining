// swift-tools-version: 5.9
import PackageDescription

// Der Weg zu Capacitor steht genau so da, wie „npx cap sync ios“ ihn schreibt. Darum ändert ein sync diese Datei nicht.
let package = Package(
    name: "MantaroTeile",
    defaultLocalization: "de",
    platforms: [.iOS(.v16)],
    products: [
        .library(name: "MantaroTeile", targets: ["MantaroTeile"])
    ],
    dependencies: [
        .package(name: "capacitor-ios", path: "../ios/App/CapApp-SPM/symlinks/capacitor-ios")
    ],
    targets: [
        // Reines Rechnen, ohne iPhone testbar
        .target(name: "MantaroKern", path: "ios/Sources/MantaroKern"),
        .target(name: "MantaroTeile", dependencies: ["MantaroKern", .product(name: "Capacitor", package: "capacitor-ios")], path: "ios/Sources/MantaroTeile"),
        .testTarget(name: "MantaroKernTests", dependencies: ["MantaroKern"], path: "ios/Tests/MantaroKernTests", resources: [.copy("laeufe")])
    ]
)
