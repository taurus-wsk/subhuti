package util

import (
	"database/sql/driver"
	"encoding/json"
	"fmt"
	"strings"
)

type StringArr []string

// Value 实现 driver.Valuer 接口，将 StringArr 转换为数据库值
func (s StringArr) Value() (driver.Value, error) {
	if len(s) == 0 {
		return nil, nil
	}

	// 将字符串数组转换为 JSON 数组
	bytes, err := json.Marshal(s)
	return string(bytes), err
}

// Scan 实现 sql.Scanner 接口，将数据库值转换为 StringArr
func (s *StringArr) Scan(value interface{}) error {
	if value == nil {
		*s = []string{}
		return nil
	}

	// 处理 JSON 格式的字符串
	var strValue string
	switch v := value.(type) {
	case string:
		strValue = v
	case []byte:
		strValue = string(v)
	default:
		return fmt.Errorf("unsupported Scan type for StringArr: %T", value)
	}

	// 如果是 JSON 数组格式，解析它
	if strings.HasPrefix(strValue, "[") && strings.HasSuffix(strValue, "]") {
		return json.Unmarshal([]byte(strValue), s)
	}

	// 否则，将字符串按逗号分割（兼容旧格式）
	*s = strings.Split(strValue, ",")
	return nil
}

// MarshalJSON 实现 json.Marshaler 接口
func (s StringArr) MarshalJSON() ([]byte, error) {
	return json.Marshal([]string(s))
}

// UnmarshalJSON 实现 json.Unmarshaler 接口
func (s *StringArr) UnmarshalJSON(data []byte) error {
	var strs []string
	if err := json.Unmarshal(data, &strs); err != nil {
		return err
	}
	*s = StringArr(strs)
	return nil
}
