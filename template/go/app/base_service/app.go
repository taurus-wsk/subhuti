package base_service

import (
	"context"
	"{{ProjectName}}/domain/base"
	"{{ProjectName}}/domain/base/aggregate"
	"{{ProjectName}}/domain/base/dto"

	"{{ProjectName}}/infra/common/email"
	"{{ProjectName}}/infra/common/encryption"
	"{{ProjectName}}/infra/repo"

	"{{ProjectName}}/infra/common/util"
	"{{ProjectName}}/infra/pkg/converter"
	"{{ProjectName}}/infra/pkg/di"
	"{{ProjectName}}/infra/pkg/elog"
	"{{ProjectName}}/infra/pkg/euuid"
	"{{ProjectName}}/infra/pkg/jwt"
	"errors"
	"math/rand"
	"strconv"
	"time"

	"github.com/google/uuid"
)

type BaseApp struct {
	repo  base.IBaseRepo
	cache di.ICache
	*di.BaseComponentNode
}

var BaseAppData *BaseApp

func (b BaseApp) Build(c *di.Container) any {
	r, err := di.GetComponent[base.IBaseRepo](c, repo.BaseRepoData.ComponentID())
	if err != nil {
		return nil
	}
	cache := c.Cache()
	return &BaseApp{
		repo:  r,
		cache: cache,
	}

}
func NewBaseApp() *BaseApp {
	BaseAppData = &BaseApp{
		BaseComponentNode: di.NewBaseComponentNode(di.NodeApplication),
	}
	return BaseAppData
}

// 1. 发送验证码
func (s *BaseApp) SendCode(ctx context.Context, req *dto.SendCodeReq) (*dto.SendCodeRes, error) {
	if err := util.ValidateEmail(req.Email); err != nil {
		return nil, err
	}

	source := rand.NewSource(time.Now().UnixNano())
	rand := rand.New(source)
	min := 100000
	max := 999999
	code := rand.Intn(max-min+1) + min
	codeStr := strconv.Itoa(code)
	err := s.cache.Set(req.Email, codeStr, 5*time.Minute)
	if err != nil {
		return nil, err
	}

	err = email.SendCodeEmail(req.Email, codeStr)
	if err != nil {
		return nil, err
	}
	res := &dto.SendCodeRes{
		Code: codeStr,
	}
	return res, nil
}

// 2. 注册
func (s *BaseApp) Register(ctx context.Context, req *dto.RegisterReq) (*dto.RegisterRes, error) {
	user := converter.DTO2Domain[dto.RegisterReq, aggregate.Base](req)

	// 校验验证码

	code := s.cache.Get(user.Email)
	if !user.CheckCode(code) {
		return nil, errors.New("code无效")
	}
	// 客户端传来的密码解密
	pwdData, err := encryption.OneDecrypt(req.Password)
	if err != nil {
		return nil, err
	}
	// 生成对外唯一ID
	user.UserId = uuid.NewString()
	user.SetPassword(pwdData) // 正式环境加密
	user.Id = euuid.New()
	// 仓储保存
	err = s.repo.Register(ctx, user)
	if err != nil {
		return nil, err
	}

	res := converter.Domain2DTO[aggregate.Base, dto.RegisterRes](user)
	return res, nil
}

// 3. 登录
func (s *BaseApp) Login(ctx context.Context, req *dto.LoginReq) (*dto.LoginRes, error) {
	user := converter.DTO2Domain[dto.LoginReq, aggregate.Base](req)

	po, err := s.repo.FindByEmail(ctx, user.Email)
	if err != nil {
		return nil, err
	}

	newPassword, err := encryption.OneDecrypt(req.Password)
	if err != nil {
		return nil, err
	}
	if encryption.BcrypCheck(po.Password, newPassword) {
		return nil, errors.New("密码错误")
	}
	claims := jwt.NewCustomClaims()
	claims.ID = po.UserId
	claims.NickName = po.UserName
	claims.Email = po.Email
	token, err := jwt.CreateToken(claims)
	if err != nil {
		return nil, err
	}
	res := &dto.LoginRes{
		JWT:      token,
		Email:    po.Email,
		UserName: po.UserName,
	}
	err = s.cache.Set(claims.ID, strconv.FormatInt(claims.StandardClaims.IssuedAt, 10), 7*24*3600*1000*time.Millisecond)
	if err != nil {
		return nil, errors.New("redis存储错误")
	}

	return res, nil
}

// 4. 修改昵称
func (s *BaseApp) UpdateName(ctx context.Context, req *dto.UpdateNameReq) (*dto.UpdateNameRes, error) {
	id := elog.GetIdFromContext(ctx, elog.UserIdKey)
	user, err := s.repo.FindByUserId(ctx, id)
	if err != nil {
		return nil, err
	}
	user.SetUsername(req.UserName)
	err = s.repo.UpdateUsername(ctx, user)
	if err != nil {
		return nil, err
	}
	res := converter.Domain2DTO[aggregate.Base, dto.UpdateNameRes](user)

	return res, nil
}

func (s *BaseApp) UpdatePassWord(ctx context.Context, req *dto.UpdatePassWordReq) (*dto.UpdatePassWordRes, error) {

	code := s.cache.Get(req.Email)
	if code != req.Code {
		return nil, errors.New("code错误")
	}
	newPassword, err := encryption.OneDecrypt(req.PassWord)
	if err != nil {
		return nil, err
	}
	user := converter.Domain2DTO[dto.UpdatePassWordReq, aggregate.Base](req)

	// user, _ := s.repo.FindByUserId(ctx, req.UserId)
	user.SetPassword(newPassword)
	err = s.repo.ChangePassword(ctx, user)
	if err != nil {
		return nil, err
	}
	res := converter.Domain2DTO[aggregate.Base, dto.UpdatePassWordRes](user)

	return res, nil
}

// 退出登录（删Token即可）
func (s *BaseApp) Logout(ctx context.Context, req *dto.LogoutReq) (*dto.LogoutRes, error) {
	id := elog.GetIdFromContext(ctx, elog.UserIdKey)
	// 2. 从 Redis 中删除用户登录状态（核心！）
	err := s.cache.Del(id)
	if err != nil {
		return nil, errors.New("退出登录失败")
	}

	// 3. 组装返回值（和你的结构体完全匹配）
	res := &dto.LogoutRes{
		UserName: req.UserName,
		UserId:   id,
	}

	return res, nil
}
