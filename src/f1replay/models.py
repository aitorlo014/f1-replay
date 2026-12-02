from dataclasses import dataclass


@dataclass
class lap:
    date_start: str
    driver_number: int
    duration_sector_1: int
    duration_sector_2: int
    duration_sector_3: int
    i1_speed: int
    i2_speed: int
    is_pit_out_lap: bool
    lap_duration: int
    lap_number: int
    meeting_key: int
    segments_sector_1: list
    segments_sector_2: list
    segments_sector_3: list
    session_key: int
    st_speed: int