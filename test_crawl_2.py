import pandas as pd # Nhập thư viện Pandas để xử lý và phân tích dữ liệu dạng bảng
import requests # Nhập thư viện Requests để gửi các yêu cầu HTTP (lấy dữ liệu từ API)
import json # Nhập thư viện JSON để xử lý dữ liệu trả về dưới dạng JSON
import os # Nhập thư viện OS để tương tác với hệ điều hành (như kiểm tra file)
import datetime # Nhập thư viện datetime để xử lý ngày tháng và giờ
import seaborn as sns # Nhập thư viện Seaborn để vẽ biểu đồ thống kê đẹp hơn
import matplotlib # Nhập thư viện Matplotlib để cấu hình chung cho biểu đồ
import matplotlib.pyplot as plt # Nhập module pyplot để tạo và tùy chỉnh biểu đồ
import sys # Nhập thư viện sys để tương tác với các tham số và chức năng hệ thống
# import jovian # Nhập thư viện Jovian để lưu notebook lên cloud (nếu cần)

# ==============================================================================
# BƯỚC 1: KHỞI TẠO MÔI TRƯỜNG & CẤU HÌNH
# Nhập thư viện và thiết lập khóa API, ID kênh.
# ==============================================================================

# --- CẤU HÌNH ---
api_key = 'AIzaSyAdLUf-9zul7x55cguI67dW7Mc_Cn3nhZA' # Khai báo biến chứa khóa API của Google (dùng để xác thực)
channel_Id = 'UCu6HtzhuJHfn1Z5GvbH8Wtg' # Khai báo ID của kênh YouTube T-Series cần lấy dữ liệu

# ==============================================================================
# BƯỚC 2: LẤY THÔNG TIN KÊNH
# Gọi API lấy thống kê chung (subscribers, video count) để nắm quy mô kênh.
# ==============================================================================

# --- LẤY THÔNG TIN KÊNH ---
url1 = f"https://www.googleapis.com/youtube/v3/channels?part=statistics&key={api_key}&id={channel_Id}" # Tạo URL API để lấy thống kê kênh
channel_info = requests.get(url1) # Gửi yêu cầu GET đến URL để lấy dữ liệu
json_data1 = json.loads(channel_info.text) # Chuyển đổi kết quả trả về (text) thành đối tượng từ điển (JSON)

channel_subscribers = int(json_data1['items'][0]['statistics']['subscriberCount']) # Lấy số người đăng ký và ép kiểu sang số nguyên
channel_videos = int(json_data1['items'][0]['statistics']['videoCount']) # Lấy tổng số video và ép kiểu sang số nguyên

print('--- CHANNEL INFO ---') # In tiêu đề phần thông tin kênh
print('Total Subscribers = ', channel_subscribers) # In ra tổng số người đăng ký
print('Total videos on this channel = ', channel_videos) # In ra tổng số video
print('-' * 30) # In dòng kẻ ngang phân cách (dấu gạch ngang lặp lại 30 lần)

# ==============================================================================
# BƯỚC 3: THU THẬP DANH SÁCH VIDEO ID
# Quét các trang tìm kiếm để lấy danh sách ID video cần phân tích.
# ==============================================================================

# --- LẤY DANH SÁCH VIDEO ID ---
limit =5 # Thiết lập số lần lặp để lấy danh sách video (mỗi lần 50 video)
video_Ids = [] # Khởi tạo danh sách rỗng để chứa các ID video tìm được
nextPageToken = "" # Khởi tạo token trang tiếp theo là rỗng (để bắt đầu từ trang đầu)

print("Dang lay du lieu video, vui long cho...") # Thông báo đang lấy dữ liệu
for i in range(limit): # Bắt đầu vòng lặp để duyệt qua các trang kết quả tìm kiếm
    url = f"https://www.googleapis.com/youtube/v3/search?key={api_key}&part=snippet&channelId={channel_Id}&maxResults=50&pageToken={nextPageToken}" # Tạo URL tìm kiếm video với token trang hiện tại
    data = json.loads(requests.get(url).text) # Gửi request và chuyển kết quả JSON sang biến data
    
    # Sửa lỗi thụt đầu dòng ở đây để chạy đúng logic
    for item in data['items']: # Duyệt qua từng mục trong danh sách kết quả trả về
        if 'videoId' in item['id']: # Kiểm tra xem mục này có phải là video không (tránh lấy nhầm playlist/channel)
            video_Id = item['id']['videoId'] # Lấy ID của video
            video_Ids.append(video_Id) # Thêm ID này vào danh sách video_Ids
    
    if 'nextPageToken' in data: # Kiểm tra xem API có trả về token trang tiếp theo không
        nextPageToken = data['nextPageToken'] # Nếu có, cập nhật token mới để dùng cho vòng lặp sau
    else: # Nếu không còn trang nào nữa
        break # Thoát khỏi vòng lặp

# ==============================================================================
# BƯỚC 4: LẤY CHI TIẾT & LƯU TRỮ DỮ LIỆU
# Gọi API lấy chi tiết từng video (view, like...) và lưu vào file CSV.
# ==============================================================================

# --- LẤY CHI TIẾT TỪNG VIDEO ---
# Tạo một DataFrame rỗng với các tên cột cụ thể để chứa dữ liệu chi tiết
data_df = pd.DataFrame(columns=['video_id','channel_id','published_date',
                             'video_title','video_description',
                             'likes','dislikes','views','comment_count'])

for i, video_Id in enumerate(video_Ids): # Duyệt qua danh sách ID video, lấy cả chỉ số index (i) và ID
    url = f"https://www.googleapis.com/youtube/v3/videos?part=statistics,snippet&key={api_key}&id={video_Id}" # Tạo URL lấy chi tiết cho từng video cụ thể
    data = json.loads(requests.get(url).text) # Gửi request và parse JSON
    try: # Bắt đầu khối try-except để tránh lỗi làm dừng chương trình (ví dụ video bị xóa)
        item = data['items'][0] # Lấy thông tin video đầu tiên (duy nhất) trong kết quả
        snippet = item['snippet'] # Lấy phần thông tin mô tả (snippet)
        stats = item['statistics'] # Lấy phần thông tin thống kê (statistics)
        
        # Tạo một dòng dữ liệu chứa các thông tin trích xuất được
        row = [video_Id, snippet['channelId'], snippet['publishedAt'],
               snippet['title'], snippet['description'],
               stats.get('likeCount', 0), stats.get('dislikeCount', 0), # Dùng .get(..., 0) để lấy like/dislike, nếu không có thì mặc định là 0
               stats.get('viewCount', 0), stats.get('commentCount', 0)] # Tương tự với view và comment
        data_df.loc[i] = row # Gán dòng dữ liệu này vào DataFrame tại vị trí i
    except: # Nếu có lỗi xảy ra trong khối try
        continue # Bỏ qua video này và đi tiếp video sau

# --- LƯU VÀ ĐỌC LẠI FILE (Để khớp với logic code gốc) ---
data_df.to_csv('tseries.csv', index=False) # Lưu DataFrame hiện tại ra file CSV, không lưu cột index

# ==============================================================================
# BƯỚC 5: LÀM SẠCH VÀ XỬ LÝ DỮ LIỆU
# Chuyển đổi kiểu dữ liệu số và tách ngày tháng năm để phân tích.
# ==============================================================================

tseries_raw_df = pd.read_csv('tseries.csv') # Đọc lại file CSV vừa lưu vào biến tseries_raw_df
tseries_df = tseries_raw_df.drop(['channel_id', 'video_id'], axis=1, inplace=False) # Tạo DataFrame mới bằng cách bỏ cột ID kênh và ID video

# --- XỬ LÝ NGÀY THÁNG ---
# Chuyển đổi cột views/likes sang số (numeric) để tính toán không bị lỗi
cols = ['views', 'likes', 'dislikes', 'comment_count'] # Danh sách các cột cần chuyển sang dạng số
tseries_df[cols] = tseries_df[cols].apply(pd.to_numeric, errors='coerce', downcast='integer') # Ép kiểu dữ liệu sang số, lỗi thì biến thành NaN

# Xử lý datetime
for i in range(tseries_df.shape[0]): # Duyệt qua từng dòng của DataFrame
    try: # Thử thực hiện chuyển đổi
        date_time_adjust = datetime.datetime.strptime(str(tseries_df['published_date'].at[i]), '%Y-%m-%dT%H:%M:%SZ') # Chuyển chuỗi ngày tháng dạng ISO sang đối tượng datetime
        tseries_df.at[i, 'published_date'] = date_time_adjust # Cập nhật lại giá trị datetime vào DataFrame
    except: # Nếu lỗi format ngày tháng
        pass # Bỏ qua

time = [] # List chứa giờ
date = [] # List chứa ngày
year = [] # List chứa năm
month = [] # List chứa tháng
day = [] # List chứa ngày trong tháng

for i in range(tseries_df.shape[0]): # Duyệt qua từng dòng để tách ngày tháng năm
    if isinstance(tseries_df['published_date'][i], datetime.datetime): # Kiểm tra nếu giá trị đã là datetime
        dt = tseries_df['published_date'][i] # Gán vào biến tạm dt
        time.append(dt.time()) # Lấy giờ thêm vào list time
        date.append(dt.date()) # Lấy ngày thêm vào list date
        year.append(dt.year) # Lấy năm thêm vào list year
        month.append(dt.month) # Lấy tháng thêm vào list month
        day.append(dt.day) # Lấy ngày (số) thêm vào list day
    else: # Nếu không phải datetime (bị lỗi trước đó)
        # Thêm giá trị None vào các list để giữ đồng bộ số lượng dòng
        time.append(None)
        date.append(None)
        year.append(None)
        month.append(None)
        day.append(None)

tseries_df.drop('published_date', inplace=True, axis=1) # Xóa cột published_date gốc
tseries_df['published_date'] = date # Tạo cột mới chứa ngày
tseries_df['published_time'] = time # Tạo cột mới chứa giờ
tseries_df['published_year'] = year # Tạo cột mới chứa năm
tseries_df['published_month'] = month # Tạo cột mới chứa tháng
tseries_df['published_day'] = day # Tạo cột mới chứa ngày trong tháng

# ==============================================================================
# BƯỚC 6: TÍNH TOÁN THỐNG KÊ CƠ BẢN
# Tính trung bình view, like, comment và in ra màn hình.
# ==============================================================================

# --- IN THỐNG KÊ CƠ BẢN ---
print('\n--- DATASET INFO ---') # In tiêu đề thông tin bộ dữ liệu
print('Number of rows = ', tseries_df.shape[0]) # In số lượng dòng
print('Number of columns = ', tseries_df.shape[1]) # In số lượng cột

AvgLikes = tseries_df['likes'].mean() # Tính trung bình cộng lượt like
AvgDislikes = tseries_df['dislikes'].mean() # Tính trung bình cộng lượt dislike
AvgViews = tseries_df['views'].mean() # Tính trung bình cộng lượt xem
AvgComments = tseries_df['comment_count'].mean() # Tính trung bình cộng lượt bình luận

print('\n--- AVERAGES ---') # In tiêu đề phần trung bình
print(f'Average views: {AvgViews:,.0f}') # In trung bình view (định dạng có dấu phẩy ngăn ngàn)
print(f'Average likes: {AvgLikes:,.0f}') # In trung bình like
print(f'Average dislikes: {AvgDislikes:,.0f}') # In trung bình dislike
print(f'Average comments: {AvgComments:,.0f}') # In trung bình comment

# ==============================================================================
# BƯỚC 7: TRỰC QUAN HÓA DỮ LIỆU
# Vẽ biểu đồ Tròn, Cột, Phân tán để minh họa dữ liệu.
# ==============================================================================

# --- VẼ BIỂU ĐỒ (PIE CHARTS) ---
# %matplotlib inline # Dòng này chỉ dùng trong Jupyter Notebook (đã comment lại vì có thể chạy script thường)
sns.set_style('darkgrid') # Thiết lập style nền lưới tối cho biểu đồ
matplotlib.rcParams['font.size'] = 14 # Cài đặt cỡ chữ mặc định là 14
matplotlib.rcParams['figure.figsize'] = (12, 5) # Cài đặt kích thước biểu đồ (rộng 12, cao 5)
matplotlib.rcParams['figure.facecolor'] = '#00000000' # Cài đặt màu nền trong suốt

fig = plt.figure() # Tạo một khung hình (figure) mới
# Biểu đồ 1: Tương tác vs Xem trung lập
ax1 = fig.add_axes([0, 0, 0.75, 0.75], aspect=1) # Thêm trục vẽ biểu đồ tròn tại vị trí quy định
pie_vars = ['Reacters','Neutral'] # Nhãn cho biểu đồ
pie_values = [tseries_df['likes'].sum()+tseries_df['dislikes'].sum(), tseries_df['views'].sum()-(tseries_df['likes'].sum()+tseries_df['dislikes'].sum())] # Tính toán giá trị
ax1.pie(pie_values, labels=pie_vars, autopct='%1.2f%%') # Vẽ biểu đồ tròn hiển thị phần trăm
ax1.set_title('Viewers who react on video') # Đặt tên cho biểu đồ

# Biểu đồ 2: Loại hình tương tác
ax2 = fig.add_axes([0.8, 0, 0.75, 0.75], aspect=1) # Thêm trục vẽ thứ 2 (lệch sang phải)
pie_vars = ['Likers','Dislikers','Commenters'] # Nhãn các loại tương tác
pie_values = [tseries_df['likes'].sum(), tseries_df['dislikes'].sum(), tseries_df['comment_count'].sum()] # Giá trị tương ứng
ax2.pie(pie_values, labels=pie_vars, autopct='%1.2f%%') # Vẽ biểu đồ tròn
ax2.set_title('Type of reacters') # Đặt tên

# Biểu đồ 3: Comment vs Không comment
ax3 = fig.add_axes([0.4, -0.75, 0.75, 0.75], aspect=1) # Thêm trục vẽ thứ 3 (phía dưới)
pie_vars = ['Comments','Non-Commenters'] # Nhãn
pie_values = [tseries_df['comment_count'].sum(), tseries_df['views'].sum()-tseries_df['comment_count'].sum()] # Giá trị
ax3.pie(pie_values, labels=pie_vars, autopct='%1.2f%%') # Vẽ biểu đồ
ax3.set_title('Viewers vs total comments') # Đặt tên
plt.show() # Hiển thị các biểu đồ tròn lên màn hình

# --- VẼ BIỂU ĐỒ (BAR CHARTS) ---
fig, (ax1, ax2, ax3) = plt.subplots(1, 3) # Tạo khung hình mới có 3 biểu đồ con nằm ngang
# Bar 1: So sánh tất cả chỉ số
bar_vars = ['Views','Subscribers','Likes','Dislikes','Comments'] # Nhãn trục X
bar_values = [tseries_df['views'].mean(), channel_subscribers, tseries_df['likes'].mean(), tseries_df['dislikes'].mean(), tseries_df['comment_count'].mean()] # Giá trị trục Y
ax1.bar(bar_vars, bar_values) # Vẽ biểu đồ cột
ax1.set_xticklabels(bar_vars, rotation=90) # Xoay nhãn trục X 90 độ cho dễ đọc
ax1.set_title('Average Metrics vs Subs') # Đặt tên

# Bar 2: Chỉ số trung bình (trừ subs)
bar_vars = ['Views','Likes','Dislikes','Comments'] # Nhãn trục X
bar_values = [tseries_df['views'].mean(), tseries_df['likes'].mean(), tseries_df['dislikes'].mean(), tseries_df['comment_count'].mean()] # Giá trị
ax2.bar(bar_vars, bar_values) # Vẽ biểu đồ
ax2.set_xticklabels(bar_vars, rotation=90) # Xoay nhãn
ax2.set_title('Average Metrics') # Đặt tên

# Bar 3: Chỉ số tương tác
bar_vars = ['Likes','Dislikes','Comments'] # Nhãn trục X
bar_values = [tseries_df['likes'].mean(), tseries_df['dislikes'].mean(), tseries_df['comment_count'].mean()] # Giá trị
ax3.bar(bar_vars, bar_values) # Vẽ biểu đồ
ax3.set_xticklabels(bar_vars, rotation=90) # Xoay nhãn
ax3.set_title('Engagement Metrics') # Đặt tên
plt.tight_layout(pad=2) # Tự động căn chỉnh khoảng cách giữa các biểu đồ
plt.show() # Hiển thị biểu đồ cột

# --- VẼ BIỂU ĐỒ (SCATTER PLOTS) ---
if not sys.warnoptions: # Kiểm tra xem hệ thống có tùy chọn cảnh báo không
    import warnings # Nhập thư viện warnings
    warnings.simplefilter("ignore") # Bỏ qua các cảnh báo để output sạch sẽ

# SCATTER THEO THÁNG
fig, (ax1, ax2, ax3, ax4) = plt.subplots(1, 4) # Tạo 4 biểu đồ con ngang hàng
# Sửa tên cột 'month' thành 'published_month'
sns.scatterplot(x=tseries_df['published_month'], y=tseries_df['views'], ax=ax1) # Vẽ điểm phân tán Tháng vs View
ax1.set_title('Views by Month') # Đặt tên
sns.scatterplot(x=tseries_df['published_month'], y=tseries_df['likes'], ax=ax2) # Vẽ điểm phân tán Tháng vs Like
ax2.set_title('Likes by Month') # Đặt tên
sns.scatterplot(x=tseries_df['published_month'], y=tseries_df['dislikes'], ax=ax3) # Vẽ điểm phân tán Tháng vs Dislike
ax3.set_title('Dislikes by Month') # Đặt tên
sns.scatterplot(x=tseries_df['published_month'], y=tseries_df['comment_count'], ax=ax4) # Vẽ điểm phân tán Tháng vs Comment
ax4.set_title('Comments by Month') # Đặt tên
plt.tight_layout(pad=3) # Căn chỉnh
plt.show() # Hiển thị biểu đồ

# SCATTER THEO NĂM
fig, (ax1, ax2, ax3, ax4) = plt.subplots(1, 4) # Tạo 4 biểu đồ con ngang hàng
# Sửa tên cột 'year' thành 'published_year'
sns.scatterplot(x=tseries_df['published_year'], y=tseries_df['views'], ax=ax1) # Vẽ điểm phân tán Năm vs View
ax1.set_title('Views by Year') # Đặt tên
sns.scatterplot(x=tseries_df['published_year'], y=tseries_df['likes'], ax=ax2) # Vẽ điểm phân tán Năm vs Like
ax2.set_title('Likes by Year') # Đặt tên
sns.scatterplot(x=tseries_df['published_year'], y=tseries_df['dislikes'], ax=ax3) # Vẽ điểm phân tán Năm vs Dislike
ax3.set_title('Dislikes by Year') # Đặt tên
sns.scatterplot(x=tseries_df['published_year'], y=tseries_df['comment_count'], ax=ax4) # Vẽ điểm phân tán Năm vs Comment
ax4.set_title('Comments by Year') # Đặt tên
plt.tight_layout(pad=3) # Căn chỉnh
plt.show() # Hiển thị biểu đồ

# ==============================================================================
# BƯỚC 8: TÌM VIDEO NỔI BẬT
# Sắp xếp và in ra video top 1 về view, comment, dislike và video mới nhất.
# ==============================================================================

# --- IN CÁC VIDEO NỔI BẬT (TOP/BOTTOM) ---
print('\n--- HIGHLIGHTS ---') # In tiêu đề

# Video nhiều view nhất
top_view = tseries_df.sort_values(by='views', ascending=False).head(1) # Sắp xếp view giảm dần và lấy dòng đầu tiên
print(f"Most Viewed Video: {top_view['video_title'].values[0]} ({top_view['views'].values[0]:,.0f} views)") # In tên video và view

# Video mới nhất
newest = tseries_df.sort_values(by='published_date', ascending=False).head(1) # Sắp xếp ngày giảm dần và lấy dòng đầu tiên
print(f"Newest Video: {newest['video_title'].values[0]} ({newest['published_date'].values[0]})") # In tên video và ngày

# Video nhiều comment nhất
top_comment = tseries_df.sort_values(by='comment_count', ascending=False).head(1) # Sắp xếp comment giảm dần lấy top 1
print(f"Most Commented: {top_comment['video_title'].values[0]} ({top_comment['comment_count'].values[0]:,.0f} comments)") # In kết quả

# Video nhiều dislike nhất
top_dislike = tseries_df.sort_values(by='dislikes', ascending=False).head(1) # Sắp xếp dislike giảm dần lấy top 1
print(f"Most Disliked: {top_dislike['video_title'].values[0]} ({top_dislike['dislikes'].values[0]:,.0f} dislikes)") # In kết quả

# --- LƯU TRÊN JOVIAN ---
project_name = "youtube-channel-tseries-analysis" # Đặt tên project Jovian
# jovian.commit(project=project_name, environment=None) # Lệnh commit project lên cloud (đang ẩn)
# jovian.commit(outputs=['tseries.csv']) # Lệnh upload file csv lên cloud (đang ẩn)
print("\n(Code finish. Uncomment Jovian lines to commit)") # Thông báo kết thúc chương trình