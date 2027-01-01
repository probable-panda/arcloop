package client
Ms :: distinct i32
sample :: proc "contextless" (t: i32) -> Ms {
    return Ms(t)
}
