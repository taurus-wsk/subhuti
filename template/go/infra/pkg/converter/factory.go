package converter

import "encoding/json"

// DTO  <-> 领域
func DTO2Domain[DTO, Domain any](dto *DTO) *Domain {
	var d Domain
	bytes, _ := json.Marshal(dto)
	_ = json.Unmarshal(bytes, &d)
	return &d
}

func Domain2DTO[Domain, DTO any](domain *Domain) *DTO {
	var dto DTO
	bytes, _ := json.Marshal(domain)
	_ = json.Unmarshal(bytes, &dto)
	return &dto
}

// 领域 <-> PO（基础层专用）
func Domain2PO[Domain, PO any](domain *Domain) *PO {
	var po PO
	bytes, _ := json.Marshal(domain)
	_ = json.Unmarshal(bytes, &po)
	return &po
}

func PO2Domain[PO, Domain any](po *PO) *Domain {
	var domain Domain
	bytes, _ := json.Marshal(po)
	_ = json.Unmarshal(bytes, &domain)
	return &domain
}

// package converter

// import (
// 	"fmt"
// 	"reflect"
// 	"sync"
// )

// // --------------------------
// // 1. 转换器接口（抽象）
// // --------------------------
// type IConverter[Source any, Target any] interface {
// 	Convert(src Source) (Target)
// }

// // --------------------------
// // 2. 全局抽象工厂
// // --------------------------
// var factory = &struct {
// 	reg sync.Map
// }{}

// // --------------------------
// // 3. 注册转换器（底层配置）
// // --------------------------
// func Register[Source, Target any](c IConverter[Source, Target]) {
// 	key := fmt.Sprintf("%T→%T", *new(Source), *new(Target))
// 	factory.reg.Store(key, c)
// }

// // --------------------------
// // 4. 核心转换（内部使用）
// // --------------------------
// func convert[Source, Target any](src Source) (Target, error) {
// 	key := fmt.Sprintf("%T→%T", src, *new(Target))
// 	val, ok := factory.reg.Load(key)
// 	if !ok {
// 		var zero Target
// 		return zero, fmt.Errorf("转换器未注册: %s", key)
// 	}
// 	conv := val.(IConverter[Source, Target])
// 	return conv.Convert(src),nil
// }

// // --------------------------
// // 🔥 🔥 🔥 你要的最终API 🔥 🔥 🔥
// // --------------------------

// // ToDomainConvert  DTO → Domain
// // 只需要指定【目标类型】，源类型自动推导！
// func ToDomainConvert[Target any](src any) (Target, error) {
// 	return convert[any, Target](src)
// }

// // ToVOConvert  Domain → VO
// func ToVOConvert[Target any](src any) (Target, error) {
// 	return convert[any, Target](src)
// }

// // ToDTOConvert  Req → DTO
// func ToDTOConvert[Target any](src any) (Target, error) {
// 	return convert[any, Target](src)
// }

// // --------------------------
// // 不报错简化版
// // --------------------------

// func MustToDomain[Target any](src any) Target {
// 	target, err := ToDomainConvert[Target](src)
// 	if err != nil {
// 		panic(err)
// 	}
// 	return target
// }

// func MustToVO[Target any](src any) Target {
// 	target, err := ToVOConvert[Target](src)
// 	if err != nil {
// 		panic(err)
// 	}
// 	return target
// }

// func MustToDTO[Target any](src any) Target {
// 	target, err := ToDTOConvert[Target](src)
// 	if err != nil {
// 		panic(err)
// 	}
// 	return target
// }

// // 你原来代码完全不动，只加这一个函数
// func ConvertType(src any, dst any) error {
// 	// 1. 尝试走你注册好的转换器
// 	if vo, err := convert[any, any](src); err == nil {
// 		reflect.ValueOf(dst).Elem().Set(reflect.ValueOf(vo).Elem())
// 		return nil
// 	}

// 	// 2. 兜底反射复制
// 	srcVal := reflect.ValueOf(src)
// 	if srcVal.Kind() == reflect.Ptr {
// 		srcVal = srcVal.Elem()
// 	}
// 	dstVal := reflect.ValueOf(dst).Elem()

// 	for i := 0; i < srcVal.NumField(); i++ {
// 		field := srcVal.Type().Field(i)
// 		dstField := dstVal.FieldByName(field.Name)
// 		if dstField.CanSet() {
// 			dstField.Set(srcVal.Field(i))
// 		}
// 	}
// 	return nil
// }
