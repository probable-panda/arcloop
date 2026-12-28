// Coordinator check for Lanternfall's two 880 × 810 Mac captures.
// Count lit positions independently of the counter and the game's state.
import AppKit

func invalid(_ message: String) -> Never {
    FileHandle.standardError.write(Data((message + "\n").utf8))
    exit(2)
}

guard CommandLine.arguments.count == 2 else {
    invalid("Usage: swift lanterns.swift <capture.png>")
}
let url = URL(fileURLWithPath: CommandLine.arguments[1])
guard let data = try? Data(contentsOf: url),
      let image = NSBitmapImageRep(data: data),
      image.pixelsWide == 880, image.pixelsHigh == 810 else {
    invalid("Expected an 880 × 810 Lanternfall capture")
}

// A lantern covers most of a horizontal line through its center.
// Four warm samples out of five tolerate the details on the paper.
func lit(row: Int, column: Int) -> Bool {
    let x = 98 + 135 * column
    let y = 175 + 48 * row
    let warm = [-30, -15, 0, 15, 30].filter { offset in
        guard let color = image.colorAt(x: x + offset, y: y)?.usingColorSpace(.sRGB) else {
            invalid("Could not read the capture in sRGB")
        }
        return color.redComponent > 0.76 && color.greenComponent > 0.22
    }
    return warm.count >= 4
}

let positions = (0..<24).filter { lit(row: $0 / 6, column: $0 % 6) }
print("\(positions.count) lit. Positions from zero, row by row: \(positions)")
exit(positions == [5] ? 0 : 1)
