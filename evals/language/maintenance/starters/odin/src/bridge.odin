package client

@(export)
f_game :: proc "c" (op, a, b, c, d: i32) -> i32 {
    switch op {
    case 1: return duration(a,b)
    case 2: return restore(a,b,c,d)
    case 3: return sentry(a,b,c,d)
    }
    return -1
}
