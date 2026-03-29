/*
 * @Author: taurus-wsk 861522196@qq.com
 * @Date: 2026-03-26 02:27:11
 * @LastEditors: taurus-wsk 861522196@qq.com
 * @LastEditTime: 2026-03-28 21:44:41
 * @FilePath: /eckert/infra/po/base.go
 * @Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
 */
package po

// UserPO 用户表结构体
type UserPO struct {
	// 🔥 继承公共模型：ID(uint64雪花ID) + 创建/更新/软删除
	BaseModel

	// 业务字段
	UserId   string `gorm:"column:user_id;uniqueIndex;type:varchar(64);not null;comment:对外唯一ID" json:"user_id"`
	UserName string `gorm:"column:user_name;type:varchar(64);not null;comment:用户名/昵称" json:"user_name"`
	Email    string `gorm:"column:email;uniqueIndex;type:varchar(128);not null;comment:邮箱" json:"email"`
	Password string `gorm:"column:password;type:varchar(255);not null;comment:密码哈希" json:"password"`
}

// TableName 表名
func (UserPO) TableName() string {
	return "user"
}

// NewUserPO 创建实例（构造函数）
func NewUserPO() *UserPO {
	return &UserPO{}
}
