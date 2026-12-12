import Foundation
import Vision
import AppKit

let path = CommandLine.arguments[1]
guard let img = NSImage(contentsOfFile: path),
      let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
    print("cannot load"); exit(1)
}
let W = Double(cg.width), H = Double(cg.height)
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.recognitionLanguages = ["zh-Hans", "en-US"]
request.usesLanguageCorrection = false
request.minimumTextHeight = 0.004
let handler = VNImageRequestHandler(cgImage: cg, options: [:])
try? handler.perform([request])
if let obs = request.results {
    for o in obs {
        if let top = o.topCandidates(1).first {
            let b = o.boundingBox
            let x = b.origin.x * W
            let y = (1 - b.origin.y - b.height) * H
            let w = b.width * W
            let h = b.height * H
            print(String(format: "%.0f\t%.0f\t%.0f\t%.0f\t%@", x, y, w, h, top.string))
        }
    }
}
