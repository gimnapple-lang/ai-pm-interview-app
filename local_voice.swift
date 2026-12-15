import Foundation
import Speech

guard CommandLine.arguments.count == 2 else { exit(2) }
guard let recognizer = SFSpeechRecognizer(locale: Locale(identifier: "zh-CN")),
      recognizer.supportsOnDeviceRecognition else {
    FileHandle.standardError.write(Data("on-device Mandarin unavailable".utf8))
    exit(3)
}

let url = URL(fileURLWithPath: CommandLine.arguments[1])
let request = SFSpeechURLRecognitionRequest(url: url)
request.requiresOnDeviceRecognition = true
request.shouldReportPartialResults = true

var best = ""
let task = recognizer.recognitionTask(with: request) { result, error in
    if let result = result {
        let text = result.bestTranscription.formattedString
        // A trailing pause can produce an empty or much shorter final callback.
        if text.count >= best.count { best = text }
        if result.isFinal {
            if !best.isEmpty { print(best) }
            exit(0)
        }
    }
    if let error = error as NSError? {
        FileHandle.standardError.write(Data("\(error.domain) \(error.code)".utf8))
        exit(4)
    }
}
RunLoop.main.run(until: Date().addingTimeInterval(40))
task.cancel()
exit(5)
