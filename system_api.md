
## 基础说明
- 基础路径: `/api/v1`
- 鉴权方式: 基于 Cookie/Session 和 JWT（请求头带 Token）
- 通用返回格式:
	```json
  {
    "code": 200, 
    "msg": "success",
    "data": {} 
  }
	```

## 1. 认证模块 (Auth)

### 1.1 用户登录

- **POST** `/auth/login`
    
- **参数**: `username`, `password`
    
- **返回**: 用户信息 (含 `role`, `force_reset_pwd` 标志位)
    

### 1.2 修改密码

- **POST** `/auth/change-password`
    
- **说明**: 强制改密或日常改密。
    
- **参数**: `old_password`, `new_password`
    

### 1.3 获取当前用户信息

- **GET** `/auth/me`
    

### 1.4 退出登录

- **POST** `/auth/logout`
    

## 2. 用户管理 (Super 专属)

### 2.1 获取用户列表

- **GET** `/users`
    
- **返回**: `[{ id, username, role, pwd_changed }]`
    

### 2.2 修改用户等级

- **PUT** `/users/<id>/role`
    
- **参数**: `role` (admin/user)
    

## 3. 核心业务模块 (Fund)

### 3.1 获取班费概览及公示板列表 (带分页)

- **GET** `/funds/board`
    
- **参数**: `page` (默认1), `size` (默认20)
    
- **说明**: 返回总余额计算 (总收入 - 已报销支出)，以及按时间倒序的收支列表 (排除被拒绝的支出)。
    
- **返回**    
- ```
    {
      "total_balance": 1500.50,
      "list": [
        {
          "id": 1,
          "type": "expense", // collect, income, expense
          "status": 1, // 0-待处理, 1-已报销, 2-已拒绝
          "amount": 200,
          "date": "2026-02-28",
          ...
        }
      ],
      "total_pages": 5
    }
    ```
    
### 3.1.1 获取全量收支记录 (Super，带分页)

- **GET** `/funds/records`
    
- **参数**: `page` (默认1), `size` (默认20)
    
- **说明**: 返回所有收支记录（包含被拒绝报销的支出），按时间倒序，用于 Super 表格总览与管理。
    
- **返回**
- ```
    {
      "list": [
        {
          "id": 7,
          "type": "expense",
          "status": 2,
          "amount": 88.5,
          "date": "2026-03-01",
          "proofs": ["/uploads/xxx.jpg"]
        }
      ],
      "total_pages": 3
    }
    ```
    

### 3.2 提交/创建 支出报销 (Admin/Super)

- **POST** `/funds/expense`
    
- **Content-Type**: `multipart/form-data`
    
- **参数**: `date`, `payer` (可选), `content`, `remark` (可选), `proofs` (文件数组 1-9张)
    

### 3.3 修改支出报销 (Super)

- **PUT** `/funds/expense/<id>`
    
- **Content-Type**: `multipart/form-data`
    
- **参数**: 支持修改所有文本字段，支持传入保留的旧图片列表以及新上传的图片文件。
    

### 3.4 审核支出报销 (Super)

- **PATCH** `/funds/expense/<id>/status`
    
- **参数**: `status` (0-待处理, 1-已报销, 2-已拒绝)
    
- **说明**: 设为报销/拒绝/撤销均复用此接口。
    

### 3.5 创建/修改 收入 (Super)

- **POST / PUT** `/funds/income` / `/funds/income/<id>`
    
- **参数**: `amount`, `income_type` (online/offline)
    

### 3.6 创建/修改 收班费 (Super)

- **POST / PUT** `/funds/collect` / `/funds/collect/<id>`
    
- **参数**: `attendees`, `per_capita`, `online_amount`, `offline_amount`
    
- **逻辑校验**: `online_amount + offline_amount == attendees * per_capita`
    

### 3.7 删除收支记录 (Super)

- **DELETE** `/funds/record/<type>/<id>`
    

## 4. 报表模块 (Super)

### 4.1 导出报表

- **GET** `/export/excel`
    
- **参数**: `start_date`, `end_date`
    
- **返回**: Excel 文件流
    
