// Local macOS decoder. Emit only two unscaled BGRA buffers to the parent process.
import AVFoundation
import CoreVideo
import Foundation

func endpoints(_ path: String) throws {
    let asset = AVURLAsset(url: URL(fileURLWithPath: path))
    let tracks = asset.tracks
    guard tracks.count == 1, tracks[0].mediaType == .video else { exit(11) }
    let reader = try AVAssetReader(asset: asset)
    let out = AVAssetReaderTrackOutput(track: tracks[0], outputSettings: [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA])
    reader.add(out)
    guard reader.startReading() else { exit(12) }
    var last = Data()
    var count = 0
    while let sample = out.copyNextSampleBuffer() {
        guard let pix = CMSampleBufferGetImageBuffer(sample),
              CVPixelBufferGetWidth(pix) == 1280, CVPixelBufferGetHeight(pix) == 1024,
              CVPixelBufferGetBytesPerRow(pix) == 5120, count < 600 else { exit(13) }
        CVPixelBufferLockBaseAddress(pix, .readOnly)
        last = Data(bytes: CVPixelBufferGetBaseAddress(pix)!, count: 5120 * 1024)
        CVPixelBufferUnlockBaseAddress(pix, .readOnly)
        if count == 0 { FileHandle.standardOutput.write(last) }
        count += 1
    }
    guard count >= 2, reader.status == .completed else { exit(14) }
    FileHandle.standardOutput.write(last)
}
try endpoints(CommandLine.arguments[1])
