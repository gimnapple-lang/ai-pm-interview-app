import Foundation
import PDFKit

guard CommandLine.arguments.count == 2,
      let document = PDFDocument(url: URL(fileURLWithPath: CommandLine.arguments[1])),
      !document.isLocked, (1...20).contains(document.pageCount) else { exit(2) }

let text = (0..<document.pageCount)
    .compactMap { document.page(at: $0)?.string }
    .joined(separator: "\n\n")
    .trimmingCharacters(in: .whitespacesAndNewlines)
guard !text.isEmpty else { exit(3) }
print(String(text.prefix(50000)))
