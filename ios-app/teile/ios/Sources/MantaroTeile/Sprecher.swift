import AudioToolbox
import AVFoundation

/// Kurze Ansagen auf Deutsch. Musik wird dabei leiser und danach wieder laut, ein Podcast hält kurz an.
/// Bei gesperrtem Bildschirm braucht die App dafür den Hintergrund-Modus „audio“. Nur vom Haupt-Thread aus benutzen.
final class Sprecher: NSObject, AVSpeechSynthesizerDelegate {
    static let da = Sprecher()

    nonisolated(unsafe) private let mund = AVSpeechSynthesizer()
    /// Ansagen, die noch nicht zu Ende sind
    private var offen: Set<ObjectIdentifier> = []
    /// Den Ton an- und abzuschalten kann dauern und darf die Oberfläche nicht aufhalten. Die beiden nächsten Werte gehören dieser Reihe.
    private let tonspur = DispatchQueue(label: "mantaro.ton")
    private lazy var stimme = Self.besteStimme()
    private var vorher: (AVAudioSession.Category, AVAudioSession.Mode, AVAudioSession.CategoryOptions)?

    override private init() {
        super.init()
        mund.delegate = self
    }

    /// Hat der Nutzer eine bessere deutsche Stimme geladen, nehmen wir die
    private static func besteStimme() -> AVSpeechSynthesisVoice? {
        AVSpeechSynthesisVoice.speechVoices().filter { $0.language == "de-DE" && $0.quality != .default }.max { $0.quality.rawValue < $1.quality.rawValue } ?? AVSpeechSynthesisVoice(language: "de-DE")
    }

    /// sofort: bricht ab, was gerade gesagt wird. Sonst kommt der Satz danach.
    func sag(_ s: String, sofort: Bool = false) {
        guard !s.isEmpty else { return }
        if sofort { offen = []; mund.stopSpeaking(at: .immediate) }
        let satz = AVSpeechUtterance(string: s)
        offen.insert(ObjectIdentifier(satz))
        tonspur.async { [self] in
            let deutsch = stimme
            if deutsch != nil { laut() }
            DispatchQueue.main.async { [self] in
                // ohne deutsche Stimme lieber still, und was inzwischen abgebrochen wurde, kommt nicht mehr
                guard let deutsch, offen.contains(ObjectIdentifier(satz)) else { return fertig(satz) }
                satz.voice = deutsch
                mund.speak(satz)
                // Meldet das iPhone das Ende nicht (Anruf, Wecker), darf die Musik trotzdem nicht leise bleiben
                DispatchQueue.main.asyncAfter(deadline: .now() + 30) { [weak self] in if let self, !self.mund.isSpeaking { self.fertig(satz) } }
            }
        }
    }

    private func laut() {
        let a = AVAudioSession.sharedInstance()
        if vorher == nil { vorher = (a.category, a.mode, a.categoryOptions) }
        do {
            try a.setCategory(.playback, mode: .voicePrompt, options: [.duckOthers, .interruptSpokenAudioAndMixWithOthers])
            try a.setActive(true)
        } catch { NSLog("Mantaro: Ton an: %@", error.localizedDescription) }
    }

    private func leise(_ versuch: Int = 0) {
        let a = AVAudioSession.sharedInstance()
        do { try a.setActive(false, options: .notifyOthersOnDeactivation) } catch where versuch < 5 {
            // Die letzte Silbe läuft noch
            return tonspur.asyncAfter(deadline: .now() + 0.3) { [self] in leise(versuch + 1) }
        } catch { NSLog("Mantaro: Ton aus: %@", error.localizedDescription) }
        if let v = vorher { vorher = nil; try? a.setCategory(v.0, mode: v.1, options: v.2) }
    }

    /// Zwei Ansagen hintereinander: Die Musik wird erst nach der letzten wieder laut
    private func fertig(_ satz: AVSpeechUtterance) {
        offen.remove(ObjectIdentifier(satz))
        guard offen.isEmpty else { return }
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.2) { [self] in if offen.isEmpty { tonspur.async { [self] in leise() } } }
    }

    func speechSynthesizer(_ s: AVSpeechSynthesizer, didFinish u: AVSpeechUtterance) { DispatchQueue.main.async { [self] in fertig(u) } }
    func speechSynthesizer(_ s: AVSpeechSynthesizer, didCancel u: AVSpeechUtterance) { DispatchQueue.main.async { [self] in fertig(u) } }

    /// Kurz vibrieren, auch wenn der Bildschirm aus ist
    func brumm() { AudioServicesPlaySystemSound(kSystemSoundID_Vibrate) }
}
