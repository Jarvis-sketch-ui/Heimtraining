import SwiftUI
import WidgetKit

struct Eintrag: TimelineEntry { let date: Date, s: Stand }

/// Jetzt, und dann zu jedem Tagesbeginn der nächsten Woche. Die App meldet sich, sobald sich etwas ändert.
struct Quelle: TimelineProvider {
    func placeholder(in context: Context) -> Eintrag { Eintrag(date: Date(), s: .muster) }
    func getSnapshot(in context: Context, completion: @escaping (Eintrag) -> Void) {
        let s = Stand.lies()
        completion(Eintrag(date: Date(), s: context.isPreview && s.tag.isEmpty ? .muster : s.fuer(Date())))
    }
    func getTimeline(in context: Context, completion: @escaping (Timeline<Eintrag>) -> Void) {
        let s = Stand.lies(), jetzt = Date(), k = Calendar.current, heute = k.startOfDay(for: jetzt)
        let tage = [jetzt] + (1...6).compactMap { k.date(byAdding: .day, value: $0, to: heute) }
        completion(Timeline(entries: tage.map { Eintrag(date: $0, s: s.fuer($0)) }, policy: .atEnd))
    }
}

/// Ab iOS 17 gehört der Grund in containerBackground, davor malt ihn die Ansicht selbst
private struct Grund: ViewModifier {
    @Environment(\.colorScheme) private var schema
    let schmal: Bool
    func body(content: Content) -> some View {
        if #available(iOS 17, *) { content.containerBackground(for: .widget) { Farbe.grund(schema) } }
        else if schmal { content }
        else { content.padding(16).frame(maxWidth: .infinity, maxHeight: .infinity).background(Farbe.grund(schema)) }
    }
}

private struct Huelle: View {
    @Environment(\.widgetFamily) private var art
    let e: Eintrag, essen: Bool
    private var schmal: Bool { [.accessoryCircular, .accessoryInline, .accessoryRectangular].contains(art) }
    var body: some View {
        Group { if essen { EssenAnsicht(s: e.s, art: art) } else { HeuteAnsicht(s: e.s, art: art) } }
            .modifier(Grund(schmal: schmal))
            .widgetURL(URL(string: "mantaro-widget://" + (essen ? "essen" : e.s.geplant > 0 && !e.s.geschafft ? "training" : "heute")))
    }
}

struct HeuteWidget: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: "heute", provider: Quelle()) { Huelle(e: $0, essen: false) }
            .configurationDisplayName("Training").description("Dein Training heute und deine Serie.")
            .supportedFamilies([.systemSmall, .systemMedium, .accessoryCircular, .accessoryRectangular, .accessoryInline])
    }
}

struct EssenWidget: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: "essen", provider: Quelle()) { Huelle(e: $0, essen: true) }
            .configurationDisplayName("Essen und Trinken").description("Kalorien, Eiweiß und Wasser von heute.")
            .supportedFamilies([.systemSmall, .systemMedium])
    }
}

@main
struct MantaroWidgets: WidgetBundle {
    var body: some Widget { HeuteWidget(); EssenWidget() }
}
