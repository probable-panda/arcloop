#![no_std]
mod clock;
mod game;

#[no_mangle]
pub extern "C" fn f_game(op: i32, a: i32, b: i32, c: i32, d: i32) -> i32 {
    match op {
        1 => game::duration(a,b),
        2 => game::restore(a,b,c,d),
        3 => game::sentry(a,b,c,d),
        _ => -1
    }
}
