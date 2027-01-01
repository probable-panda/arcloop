package client

delta :: proc "contextless" (a, b: Ms) -> Ms {
    return b-a
}
duration :: proc "contextless" (a, b: i32) -> i32 {
    return i32(delta(sample(a), sample(b)))
}
restore :: proc "contextless" (version, room, flags, check: i32) -> i32 {
    if version != 1 || room < 0 || room > 99 || flags < 0 || flags > 3 || check != 0 {
        return -1
    }
    return room*10+flags
}
sentry :: proc "contextless" (alert, seen, power, crouch: i32) -> i32 {
    if seen != 0 { return 3 }
    return 0
}
