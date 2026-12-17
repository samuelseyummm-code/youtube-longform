// Platzhalterstimme (macOS Daniel), bis GEMINI_API_KEY für "Charon" vorliegt.
// Schreibt pro Satz eine WAV-Datei und die exakten Wortzeiten (Marker der Sprachsynthese).
// Aufruf: swift tts_platzhalter.swift satz.txt ausgabeordner
import AVFoundation
import Foundation

let args = CommandLine.arguments
let lines = try! String(contentsOfFile: args[1], encoding: .utf8)
    .split(separator: "\n").map(String.init).filter { !$0.isEmpty }
let out = args[2]
let synth = AVSpeechSynthesizer()
var result: [[String: Any]] = []

for (i, text) in lines.enumerated() {
    let u = AVSpeechUtterance(string: text)
    u.voice = AVSpeechSynthesisVoice(identifier: "com.apple.voice.compact.en-GB.Daniel")
    u.rate = 0.44
    u.pitchMultiplier = 0.82
    var samples: [Float] = []
    var rate = 22050.0
    var words: [[String: Any]] = []
    var done = false
    synth.write(u, toBufferCallback: { buf in
        guard let pcm = buf as? AVAudioPCMBuffer, pcm.frameLength > 0 else { done = true; return }
        rate = pcm.format.sampleRate
        if let f = pcm.floatChannelData {
            samples.append(contentsOf: UnsafeBufferPointer(start: f[0], count: Int(pcm.frameLength)))
        } else if let s = pcm.int16ChannelData {
            for k in 0..<Int(pcm.frameLength) { samples.append(Float(s[0][k]) / 32768) }
        }
    }, toMarkerCallback: { markers in
        for m in markers where m.mark == .word {
            let r = Range(m.textRange, in: text)!
            words.append(["word": String(text[r]), "sample": m.byteSampleOffset])
        }
    })
    while !done { RunLoop.current.run(until: Date().addingTimeInterval(0.02)) }
    let fmt = AVAudioFormat(standardFormatWithSampleRate: rate, channels: 1)!
    let file = try! AVAudioFile(forWriting: URL(fileURLWithPath: "\(out)/satz_\(i).wav"), settings: fmt.settings)
    let b = AVAudioPCMBuffer(pcmFormat: fmt, frameCapacity: AVAudioFrameCount(samples.count))!
    b.frameLength = AVAudioFrameCount(samples.count)
    samples.withUnsafeBufferPointer { b.floatChannelData![0].update(from: $0.baseAddress!, count: samples.count) }
    try! file.write(from: b)
    result.append(["text": text, "rate": rate, "samples": samples.count, "words": words])
}
let data = try! JSONSerialization.data(withJSONObject: result, options: .prettyPrinted)
try! data.write(to: URL(fileURLWithPath: "\(out)/woerter_roh.json"))
print("ok", lines.count)
