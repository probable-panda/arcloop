import SwiftUI
import Foundation

// Pure test doubles, local to this executable. No UIKit device or event construction.
protocol UIViewRepresentable { typealias Context = Void }
class UIView {
    var bounds: CGRect
    var isMultipleTouchEnabled = false
    var backgroundColor = Color.clear
    init(frame: CGRect) { bounds = frame }
    required init?(coder: NSCoder) { return nil }
    func touchesBegan(_ contacts: Set<UITouch>, with event: UIEvent?) {}
    func touchesMoved(_ contacts: Set<UITouch>, with event: UIEvent?) {}
    func touchesEnded(_ contacts: Set<UITouch>, with event: UIEvent?) {}
    func touchesCancelled(_ contacts: Set<UITouch>, with event: UIEvent?) {}
}
final class UITouch: NSObject {
    enum Kind { case direct, pencil, indirect }
    let type: Kind
    private var point, prior: CGPoint
    init(_ kind: Kind, _ x: CGFloat, _ y: CGFloat) {
        type = kind
        point = CGPoint(x:x,y:y)
        prior = point
    }
    func move(_ x: CGFloat, _ y: CGFloat) {
        prior = point
        point = CGPoint(x:x,y:y)
    }
    func preciseLocation(in view: UIView) -> CGPoint { point }
    func location(in view: UIView) -> CGPoint { CGPoint(x:point.x.rounded(),y:point.y.rounded()) }
    func previousLocation(in view: UIView) -> CGPoint { prior }
}
struct UIEvent {
    let tip: UITouch
    let samples: [UITouch]
    func coalescedTouches(for contact: UITouch) -> [UITouch]? {
        contact === tip ? samples : nil
    }
}

func expect(_ condition: Bool, _ name: String) {
    guard condition else { print("FAIL",name); exit(1) }
    print("PASS",name)
}

@main struct ContactChecks {
    static func main() throws {
        let folder = URL(fileURLWithPath:CommandLine.arguments[1])
        let studio = Studio(folder:folder)
        // The fitted 1200 x 800 canvas has margins (18, 16) at this size.
        let size = CGSize(width:1236,height:832)
        var phases = [StrokePhase]()
        let camera = Binding(get:{ studio.camera },set:{ studio.camera = $0 })
        let pad = Pad(camera:camera) { points,phase in
            phases.append(phase)
            studio.sample(points,size:size,phase:phase)
        }
        let surface = pad.makeUIView(context:())
        surface.bounds = CGRect(origin:.zero,size:size)
        let initial = studio.camera.rect(size)
        let a = UITouch(.direct,518,416), b = UITouch(.direct,718,416)
        surface.touchesBegan([a],with:nil)
        a.move(530,412)
        surface.touchesMoved([a],with:nil)
        surface.touchesEnded([a],with:nil)
        expect(phases.isEmpty && studio.camera.rect(size) == initial && studio.book.current.marks.isEmpty,
               "single direct contact leaves neither ink nor a pan")

        a.move(518,416)
        surface.touchesBegan([a,b],with:nil)
        a.move(458,441)
        b.move(858,441)
        surface.touchesMoved([a,b],with:nil)
        let zoomed = studio.camera.rect(size)
        expect(surface.isMultipleTouchEnabled && phases.isEmpty && studio.camera.zoom == 2 &&
               zoomed.midX == 658 && zoomed.midY == 441, "two fingers produce 2x zoom and pan by (40,25)")
        let rest = UITouch(.direct,430,300)
        surface.touchesBegan([rest],with:nil)
        rest.move(220,244)
        surface.touchesMoved([rest],with:nil)
        expect(phases.isEmpty && studio.camera.rect(size) == zoomed, "third direct contact cannot draw or move camera")
        surface.touchesCancelled([rest],with:nil)

        let tip = UITouch(.pencil,658.5,441.5)
        surface.touchesBegan([tip,rest],with:nil)
        a.move(561,204)
        surface.touchesBegan([UITouch(.direct,100,100)],with:nil)
        surface.touchesMoved([a,b,rest],with:nil)
        surface.touchesEnded([b],with:nil)
        expect(phases == [.began] && studio.camera.rect(size) == zoomed,
               "Pencil wins mixed begin and ignores surrounding direct movement and lift")
        tip.move(670.5,449.5)
        let event = UIEvent(tip:tip,samples:[UITouch(.pencil,660.5,443.5),UITouch(.pencil,666.5,447.5),tip])
        surface.touchesMoved([a,tip],with:event)
        tip.move(676.5,451.5)
        surface.touchesMoved([tip],with:nil)
        tip.move(680.5,453.5)
        surface.touchesEnded([tip],with:nil)
        surface.touchesEnded([rest,a],with:nil)
        let expected = [CGPoint(x:600.25,y:400.25),CGPoint(x:601.25,y:401.25),
                        CGPoint(x:604.25,y:403.25),CGPoint(x:606.25,y:404.25),
                        CGPoint(x:609.25,y:405.25),CGPoint(x:611.25,y:406.25)]
        expect(phases == [.began,.moved,.moved,.ended] && studio.book.current.marks.count == 1 &&
               studio.book.current.marks.first?.points == expected,
               "six precise points in order after zoom, coalesced move, fallback move and lift")
        let first = studio.book.current
        let aborted = UITouch(.pencil,511,360)
        surface.touchesBegan([aborted],with:nil)
        aborted.move(521,370)
        surface.touchesMoved([aborted],with:nil)
        surface.touchesCancelled([aborted],with:nil)
        surface.touchesEnded([aborted],with:nil)
        expect(phases.suffix(3) == [.began,.moved,.cancelled] && studio.draft == nil &&
               studio.book.current == first, "cancellation discards the draft and late lift cannot commit it")

        let second = UITouch(.pencil,658.5,441.5)
        studio.erasing = true
        surface.touchesBegan([second],with:nil)
        surface.touchesCancelled([rest],with:nil)
        second.move(682.5,453.5)
        surface.touchesEnded([second],with:nil)
        let marks = studio.book.current.marks
        expect(marks.count == 2 && marks[0] == first.marks[0] && marks[1].color == nil &&
               marks[1].points == [expected[0],CGPoint(x:612.25,y:406.25)],
               "second Pencil stroke erases after cancellation, unrelated cancellation ignored")
        studio.suspend()
        let restored = try Book.read(studio.document)
        expect(studio.saved && restored == studio.book, "both marks survive production save and reload")
    }
}
