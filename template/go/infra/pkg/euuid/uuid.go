package euuid

import (
	"fmt"
	"strconv"
	"sync"
	"time"
)

const (
	nano = 1000 * 1000
)

const (
	WorkerBits   = 13
	SequenceBits = 10                        // sequence
	MaxSequence  = -1 ^ (-1 << SequenceBits) // sequence mask
	CheckSumBits = 1
)

var (
	zeroZone, _ = time.LoadLocation("UTC")
	Since       = time.Date(2024, 3, 14, 0, 0, 0, 0, zeroZone).UnixNano() / nano
)

type SnowFlake struct {
	lastTimestamp uint64
	worker        uint32
	sequence      uint32
	lock          sync.Mutex
}

// TODO 在高并发情况下，会有性能问题，因为多中心会导致数据在微观层面不连续
func (sf *SnowFlake) uint64() uint64 {
	ret := (sf.lastTimestamp << (WorkerBits + SequenceBits + CheckSumBits)) |
		(uint64(sf.worker) << (SequenceBits + CheckSumBits)) |
		uint64(sf.sequence)<<CheckSumBits
	return checkSum(ret)
}

func (sf *SnowFlake) Next() (uint64, error) {
	sf.lock.Lock()
	defer sf.lock.Unlock()

	ts := timestamp()
	if ts == sf.lastTimestamp {
		sf.sequence = (sf.sequence + 1) & MaxSequence
		if sf.sequence == 0 {
			ts = tilNextMillis(ts)
		}
	} else {
		sf.sequence = 0
	}

	if ts < sf.lastTimestamp {
		return 0, fmt.Errorf("Invalid timestamp: %v - precedes %v", ts, sf)
	}
	sf.lastTimestamp = ts
	return sf.uint64(), nil
}

func NewSnowFlake(workerID uint32) (*SnowFlake, error) {
	return &SnowFlake{
		worker: workerID,
	}, nil
}

func timestamp() uint64 {
	return uint64(time.Now().UnixNano()/nano - Since)
}

func tilNextMillis(ts uint64) uint64 {
	i := timestamp()
	for i <= ts {
		i = timestamp()
	}
	return i
}

func checkSum(src uint64) uint64 {
	if ValidateID(src) {
		return src
	}
	src |= 0x01
	return src
}

func ValidateID(src uint64) bool {
	ret := 0
	for i := 0; i < 64; i++ {
		if (src & (1 << i)) != 0 {
			ret++
		}
	}

	return ret%2 == 0
}

func ConvertTime2ID(t time.Time) uint64 {
	ret := uint64(t.UnixNano()/nano - Since)

	return ret << (WorkerBits + SequenceBits + CheckSumBits)
}

type UUID uint64

var IDGenr *SnowFlake

func InitUUID() {
	var num uint32 = 0
	// 固定0 分布式的时候要传变量抢
	IDGenr, _ = NewSnowFlake(num)
}

func New() uint64 {
	i, _ := IDGenr.Next()
	return i
}

func String(uid uint64) string {
	return strconv.FormatUint(uid, 10)
}

func StringID2Uint64(id string) uint64 {
	uintID, err := strconv.ParseUint(id, 10, 64)
	if err != nil {
		return 0
	}
	return uintID
}
