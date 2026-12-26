// PE2: local-only macOS decoder. Pipe 4x4 RGB sums, never export source frames.
import AVFoundation
import CoreVideo
import Foundation

func sums(_ pix: CVPixelBuffer) -> Data {
    CVPixelBufferLockBaseAddress(pix, .readOnly)
    defer { CVPixelBufferUnlockBaseAddress(pix, .readOnly) }
    let row = CVPixelBufferGetBytesPerRow(pix)
    let p = CVPixelBufferGetBaseAddress(pix)!.assumingMemoryBound(to: UInt8.self)
    var values = [UInt16](repeating: 0, count: 320*256)
    for y in 0..<1024 {
        for x in 0..<1280 {
            let j = y*row + x*4
            values[(y/4)*320+x/4] += UInt16(p[j]) + UInt16(p[j+1]) + UInt16(p[j+2])
        }
    }
    return values.withUnsafeBytes { Data($0) }
}

func read(_ path: String) throws {
    let asset = AVURLAsset(url: URL(fileURLWithPath: path))
    let tracks = asset.tracks
    guard tracks.count == 1, tracks[0].mediaType == .video else { exit(11) }
    let tags = asset.metadata + tracks[0].metadata
    for item in tags {
        let key = (item.identifier?.rawValue ?? "").lowercased()
        if ["artist","author","location","gps","owner","patient","serial","title","person"]
            .contains(where: { key.contains($0) }) { exit(15) }
    }
    let reader = try AVAssetReader(asset: asset)
    let output = AVAssetReaderTrackOutput(track: tracks[0], outputSettings: [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA])
    reader.add(output)
    guard reader.startReading() else { exit(12) }
    var last: CVPixelBuffer?
    var i = 0
    var time = CMTime.invalid
    while let sample = output.copyNextSampleBuffer() {
        let next = CMSampleBufferGetPresentationTimeStamp(sample)
        guard let pix = CMSampleBufferGetImageBuffer(sample), next.isNumeric,
              (i == 0 || next > time), CVPixelBufferGetWidth(pix) == 1280,
              CVPixelBufferGetHeight(pix) == 1024, i < 600 else { exit(13) }
        time = next
        last = pix
        if i % 5 == 0 { FileHandle.standardOutput.write(sums(pix)) }
        i += 1
    }
    guard i >= 2, reader.status == .completed else { exit(14) }
    if (i-1) % 5 != 0 { FileHandle.standardOutput.write(sums(last!)) }
    var count = UInt32(i).littleEndian
    withUnsafeBytes(of: &count) { FileHandle.standardOutput.write(Data($0)) }
}
try read(CommandLine.arguments[1])
