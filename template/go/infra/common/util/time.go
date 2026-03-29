package util

import "time"

func GetTime() time.Time {
	loc, _ := time.LoadLocation("Asia/Shanghai")
	specificTime := time.Date(2022, time.March, 15, 10, 30, 0, 0, loc)
	return specificTime
}
