use crate::clock::{sample, Ms};
fn delta(a: Ms, b: Ms) -> Ms { Ms(b.0 - a.0) }
pub fn duration(a: i32, b: i32) -> i32 {
    delta(sample(a), sample(b)).0
}
pub fn restore(version: i32, room: i32, flags: i32, check: i32) -> i32 {
    if version != 1 || !(0..=99).contains(&room) || !(0..=3).contains(&flags) || check != 0 {
        return -1;
    }
    room*10+flags
}
pub fn sentry(_alert: i32, seen: i32, _power: i32, _crouch: i32) -> i32 {
    if seen != 0 { 3 } else { 0 }
}
