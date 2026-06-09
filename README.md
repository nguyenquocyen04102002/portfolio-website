# Portfolio Designer — Full Stack App

React frontend + Python FastAPI backend cho hệ thống quản lý và hiển thị portfolio.

---

## Cấu trúc dự án

```
portfolio/
├── backend/
│   ├── main.py            # FastAPI app (toàn bộ API)
│   ├── requirements.txt   # Python dependencies
│   ├── .env.example       # Cấu hình DB
│   └── seed.sql           # Dữ liệu mẫu
└── frontend/
    ├── src/
    │   ├── App.jsx        # Toàn bộ React app
    │   ├── App.css        # Stylesheet
    │   └── main.jsx       # Entry point
    ├── index.html
    ├── package.json
    └── vite.config.js
```

---

## 1. Cài đặt Database

1. Đảm bảo PostgreSQL đang chạy
2. Tạo database và bảng (chạy file SQL trong đề bài)
3. Nạp dữ liệu mẫu (tuỳ chọn):

```bash
psql -U postgres -d PortfolioDesigner -f backend/seed.sql
```

---

## 2. Chạy Backend (FastAPI)

```bash
cd backend

# Tạo virtual environment
python -m venv venv
source venv/bin/activate        # Linux/Mac
# hoặc: venv\Scripts\activate   # Windows

# Cài dependencies
pip install -r requirements.txt

# Cấu hình database
cp .env.example .env
# Sửa .env: nhập DB_PASSWORD của bạn

# Chạy server
uvicorn main:app --reload --port 8000
```

API sẽ chạy tại: http://localhost:8000
Swagger UI: http://localhost:8000/docs

---

## 3. Chạy Frontend (React)

```bash
cd frontend

# Cài dependencies
npm install

# Chạy dev server
npm run dev
```

App sẽ chạy tại: http://localhost:3000

---

## API Endpoints

| Method | Endpoint                   | Mô tả                          |
|--------|----------------------------|-------------------------------|
| GET    | /api/projects              | Danh sách dự án (filter, search, page) |
| GET    | /api/projects/featured     | Dự án nổi bật                 |
| GET    | /api/projects/{id}         | Chi tiết dự án + media         |
| POST   | /api/projects              | Tạo dự án mới                 |
| PUT    | /api/projects/{id}         | Cập nhật dự án                |
| DELETE | /api/projects/{id}         | Xoá dự án                     |
| GET    | /api/categories            | Danh sách category             |
| POST   | /api/categories            | Tạo category                  |
| GET    | /api/tags                  | Danh sách tag                 |
| POST   | /api/tags                  | Tạo tag                       |
| POST   | /api/media                 | Thêm media cho project         |
| DELETE | /api/media/{id}            | Xoá media                     |
| GET    | /api/stats                 | Thống kê tổng quan            |

### Query Parameters cho GET /api/projects

| Param         | Kiểu    | Mô tả                              |
|---------------|---------|------------------------------------|
| category_id   | int     | Lọc theo category                  |
| tag_id        | int     | Lọc theo tag                       |
| featured      | bool    | Chỉ hiện dự án nổi bật            |
| search        | string  | Tìm theo title/description/client  |
| page          | int     | Trang hiện tại (mặc định: 1)       |
| limit         | int     | Số item/trang (mặc định: 12)       |

---

## Tính năng

**Frontend**
- Hero section với animated orbs và stats
- Filter theo category, featured, search
- Masonry grid với hover overlay
- Modal chi tiết với gallery ảnh
- Pagination
- Skeleton loading
- Responsive (mobile/desktop)

**Backend**
- REST API đầy đủ CRUD
- Pagination + filtering
- JOIN nhiều bảng (categories, tags, media)
- CORS configured cho dev

---

## Ghi chú môi trường

Đảm bảo PostgreSQL đang chạy trước khi start backend.
Biến môi trường DB lấy từ file `.env` (copy từ `.env.example`).
