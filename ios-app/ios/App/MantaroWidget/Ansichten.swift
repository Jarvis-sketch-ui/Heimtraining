import SwiftUI
import WidgetKit

/// Farben wie in der App: Schwarz und Weiß tragen alles, Farbe steht nur in den Diagrammen.
enum Farbe {
    static let gruen = Color(red: 0, green: 0.722, blue: 0.58), orange = Color(red: 0.949, green: 0.651, blue: 0)
    static let blau = Color(red: 0.145, green: 0.49, blue: 0.878), rosa = Color(red: 0.886, green: 0.376, blue: 0.604)
    /// Die Akzentfarbe aus der App, zum Beispiel "#7c5cff". Leer heißt „Ohne Farbe“, dann Schwarz oder Weiß
    static func gewaehlt(_ h: String) -> Color {
        guard h.count == 7, let n = Int(h.dropFirst(), radix: 16) else { return .primary }
        return Color(red: Double(n >> 16 & 255) / 255, green: Double(n >> 8 & 255) / 255, blue: Double(n & 255) / 255)
    }
    static func grund(_ s: ColorScheme) -> Color { s == .dark ? Color(red: 0.045, green: 0.047, blue: 0.06) : .white }
}

/// Ein unten offener Bogen, wie auf „Heute“
struct Bogen: View {
    var anteil: Double, farbe: Color, dicke: CGFloat = 9
    var body: some View {
        ZStack {
            Circle().trim(from: 0, to: 0.75).stroke(farbe.opacity(0.2), style: StrokeStyle(lineWidth: dicke, lineCap: .round))
            if anteil > 0 { Circle().trim(from: 0, to: 0.75 * min(1, anteil)).stroke(farbe, style: StrokeStyle(lineWidth: dicke, lineCap: .round)) }
        }
        .rotationEffect(.degrees(135)).padding(dicke / 2)
    }
}

private func zahl(_ n: Int) -> String { n.formatted(.number.locale(Locale(identifier: "de_DE"))) }
private func tage(_ n: Int) -> String { n == 1 ? "1 Tag" : "\(n) Tage" }

struct HeuteAnsicht: View {
    let s: Stand, art: WidgetFamily
    private var ueber: String { s.tag.isEmpty ? "Mantaro" : s.geschafft ? "Geschafft" : s.geplant > 0 ? "Training" : s.fertig > 0 ? "Training" : "Ruhetag" }
    private var unter: String {
        if s.tag.isEmpty { return "Öffne die App einmal" }
        if s.geschafft || s.geplant == 0 { return s.naechstes.isEmpty ? "" : "Weiter: " + s.naechstes }
        return s.fertig == 0 ? "\(s.geplant) Sätze warten" : "Noch \(s.geplant - s.fertig) \(s.geplant - s.fertig == 1 ? "Satz" : "Sätze")"
    }
    private var bogen: some View {
        ZStack {
            Bogen(anteil: s.anteil, farbe: Farbe.gewaehlt(s.farbe))
            if s.geplant > 0 || s.fertig > 0 {
                VStack(spacing: -2) {
                    Text("\(s.fertig)").font(.system(size: 26, weight: .semibold)).minimumScaleFactor(0.6)
                    if s.geplant > 0 { Text("von \(s.geplant)").font(.system(size: 13, weight: .medium)).foregroundStyle(.secondary) }
                }.lineLimit(1).padding(.horizontal, 14)
            } else { Image("Manta").resizable().scaledToFit().frame(width: 62).foregroundStyle(.primary) }
        }.aspectRatio(1, contentMode: .fit)
    }

    var body: some View {
        switch art {
        case .accessoryCircular:
            ZStack { AccessoryWidgetBackground(); Bogen(anteil: s.anteil, farbe: .primary, dicke: 5).padding(3); Text("\(s.fertig)").font(.system(size: 20, weight: .semibold)) }
                .accessibilityLabel("\(s.fertig) von \(s.geplant) Sätzen")
        case .accessoryInline:
            Text(s.geplant > 0 && !s.geschafft ? "\(s.fertig) von \(s.geplant) Sätzen" : s.serie > 1 ? "Serie: \(tage(s.serie))" : ueber)
        case .accessoryRectangular:
            VStack(alignment: .leading, spacing: 1) {
                Text(ueber).font(.headline)
                if !unter.isEmpty { Text(unter) }
                if s.serie > 1 { Text("Serie: \(tage(s.serie))").foregroundStyle(.secondary) }
            }.frame(maxWidth: .infinity, alignment: .leading)
        case .systemMedium:
            HStack(spacing: 18) {
                bogen
                VStack(alignment: .leading, spacing: 3) {
                    Text(ueber).font(.system(size: 20, weight: .semibold))
                    if !unter.isEmpty { Text(unter).foregroundStyle(.secondary) }
                    if s.geplant > 0 && !s.geschafft { ForEach(s.uebungen.prefix(2), id: \.self) { Text($0) } }
                    Spacer(minLength: 2)
                    if s.serie > 1 { Label(tage(s.serie), systemImage: "flame.fill").labelStyle(Flamme()) }
                }.font(.system(size: 15, weight: .medium)).lineLimit(1).minimumScaleFactor(0.8).frame(maxWidth: .infinity, alignment: .leading)
            }
        default:
            VStack(spacing: 6) {
                bogen
                Text(s.geplant > 0 && !s.geschafft ? unter : s.geschafft && s.serie > 1 ? "Serie: \(tage(s.serie))" : s.tag.isEmpty || unter.isEmpty ? ueber : unter)
                    .font(.system(size: 15, weight: .medium)).lineLimit(1).minimumScaleFactor(0.75)
            }
        }
    }
}

private struct Flamme: LabelStyle {
    func makeBody(configuration: Configuration) -> some View { HStack(spacing: 5) { configuration.icon.foregroundStyle(Farbe.orange); configuration.title } }
}

struct EssenAnsicht: View {
    let s: Stand, art: WidgetFamily
    private func teil(_ name: String, _ wert: Int, _ ziel: Int, _ einheit: String, _ f: Color) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            HStack(alignment: .firstTextBaseline) {
                Text(name).foregroundStyle(.secondary); Spacer(minLength: 4)
                Text("\(zahl(wert)) / \(zahl(ziel)) \(einheit)").privacySensitive()
            }.font(.system(size: 14, weight: .medium)).lineLimit(1).minimumScaleFactor(0.75)
            GeometryReader { g in
                Capsule().fill(f.opacity(0.2)).overlay(alignment: .leading) { Capsule().fill(f).frame(width: g.size.width * min(1, ziel > 0 ? Double(wert) / Double(ziel) : 0)) }
            }.frame(height: 7).privacySensitive()
        }
    }

    var body: some View {
        if let e = s.essen, e.kz > 0 {
            let bogen = ZStack {
                Bogen(anteil: Double(e.k) / Double(e.kz), farbe: Farbe.gewaehlt(s.farbe))
                VStack(spacing: -1) {
                    Text(zahl(e.k)).font(.system(size: 22, weight: .semibold)).minimumScaleFactor(0.6)
                    Text("kcal").font(.system(size: 13, weight: .medium)).foregroundStyle(.secondary)
                }.lineLimit(1).padding(.horizontal, 16)
            }.aspectRatio(1, contentMode: .fit).privacySensitive()
            if art == .systemMedium {
                HStack(spacing: 18) {
                    bogen
                    VStack(spacing: 14) { teil("Eiweiß", e.p, e.pz, "g", Farbe.gruen); teil("Wasser", e.w, e.wz, "ml", Farbe.blau) }
                }
            } else {
                VStack(spacing: 6) { bogen; Text("von \(zahl(e.kz))").font(.system(size: 15, weight: .medium)).foregroundStyle(.secondary) }
            }
        } else {
            VStack(spacing: 8) {
                Image("Manta").resizable().scaledToFit().frame(width: 62)
                Text("Trag in der App dein Gewicht ein").font(.system(size: 15, weight: .medium)).multilineTextAlignment(.center)
            }
        }
    }
}
