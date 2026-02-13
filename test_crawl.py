import pandas as pd # Nhập thư viện Pandas để xử lý bảng dữ liệu
import requests # Nhập thư viện Requests để gửi yêu cầu HTTP đến API
import json # Nhập thư viện JSON để xử lý dữ liệu trả về định dạng JSON

api_key = 'AIzaSyCfHzaPBTIRq7h3dZ-2Q76WiQBOEOiYnm0' # Khai báo biến chứa khóa API của Google (Lưu ý: Không nên để lộ key này)

channel_Id = 'UC1ES33pJVEseeqrQFD2CWOA' # Khai báo ID của kênh YouTube cần lấy dữ liệu (T-Series)

url1 = f"https://www.googleapis.com/youtube/v3/channels?part=statistics&key={api_key}&id={channel_Id}" # Tạo URL để lấy thông tin thống kê của kênh
channel_info = requests.get(url1) # Gửi yêu cầu GET đến URL trên để lấy dữ liệu
json_data1 = json.loads(channel_info.text) # Chuyển đổi dữ liệu văn bản trả về thành đối tượng JSON (dictionary)
json_data1 # Hiển thị dữ liệu JSON vừa lấy được ra màn hình

channel_subscribers = int(json_data1['items'][0]['statistics']['subscriberCount']); # Trích xuất và ép kiểu số nguyên cho số lượng người đăng ký
channel_videos = int(json_data1['items'][0]['statistics']['videoCount']); # Trích xuất và ép kiểu số nguyên cho tổng số video

print('Total Subsribers = ',channel_subscribers,'\nTotal videos on this channel = ',channel_videos) # In ra màn hình tổng số người đăng ký và tổng số video

limit = 15 # Thiết lập số trang kết quả muốn lấy (mỗi trang 50 video)
video_Ids = [] # Khởi tạo danh sách rỗng để chứa các ID video
nextPageToken ="" # Khởi tạo token trang tiếp theo là rỗng
for i in range(limit): # Bắt đầu vòng lặp để duyệt qua các trang kết quả (Lưu ý: Logic bên dưới đang sai thụt đầu dòng)
    url = f"https://www.googleapis.com/youtube/v3/search?key={api_key}&part=snippet&channelId={channel_Id}&maxResults=50&pageToken={nextPageToken}" # Tạo URL tìm kiếm video trong kênh với token trang hiện tại
    data = json.loads(requests.get(url).text) # Gửi request và chuyển kết quả sang JSON
for item in data['items']: # Lặp qua từng video trong danh sách trả về (Lưu ý: Đoạn này lẽ ra phải thụt vào trong vòng lặp trên)
    video_Id = item['id']['videoId'] # Lấy ID của video hiện tại
    video_Ids.append(video_Id)  # Thêm ID video vào danh sách lưu trữ
nextPageToken = data['nextPageToken'] # Lấy token của trang tiếp theo để dùng cho lần lặp sau (Lưu ý: Cũng phải thụt vào trong)

data_df = pd.DataFrame(columns=['video_id','channel_id','published_date', 
                             'video_title','video_description',
                             'likes','dislikes','views','comment_count']) # Tạo một DataFrame rỗng với các tên cột định sẵn
data_df.head() # Hiển thị 5 dòng đầu của DataFrame (lúc này đang rỗng)
for i,video_Id in enumerate(video_Ids): # Lặp qua danh sách các ID video đã lấy được, kèm theo chỉ số index i
    url = f"https://www.googleapis.com/youtube/v3/videos?part=statistics,snippet&key={api_key}&id={video_Id}" # Tạo URL để lấy chi tiết từng video
    data = json.loads(requests.get(url).text) # Gửi request và parse JSON
    channel_id = data['items'][0]['snippet']['channelId']       # Lấy ID kênh từ kết quả
    published_date = data['items'][0]['snippet']['publishedAt']    # Lấy ngày xuất bản video
    video_title =  data['items'][0]['snippet']['title']     # Lấy tiêu đề video
    video_description = data['items'][0]['snippet']['description'] # Lấy mô tả video
    likes =  data["items"][0]["statistics"]["likeCount"] # Lấy số lượt thích
    dislikes = data["items"][0]["statistics"]["dislikeCount"] # Lấy số lượt không thích
    views = data["items"][0]["statistics"]["viewCount"] # Lấy số lượt xem
    comment_count = data["items"][0]["statistics"]['commentCount'] # Lấy số lượng bình luận
    row = [video_Id,channel_id,published_date,
           video_title,video_description,
           likes,dislikes,views,comment_count] # Tạo một danh sách chứa các thông tin của dòng hiện tại
    data_df.loc[i]=row # Gán dòng dữ liệu này vào DataFrame tại vị trí i

import os # Nhập thư viện OS để tương tác với hệ điều hành
os.listdir() # Liệt kê các file trong thư mục hiện tại

tseries_raw_df = pd.read_csv('tseries.csv') # Đọc file CSV tên 'tseries.csv' vào DataFrame (Lưu ý: File này chưa được tạo ở các bước trên)
tseries_raw_df # Hiển thị DataFrame vừa đọc
tseries_df = tseries_raw_df.drop(['channel_id', 'video_id'], axis =1, inplace = False) # Tạo DF mới bằng cách bỏ cột channel_id và video_id
tseries_df # Hiển thị DataFrame sau khi bỏ cột
import datetime # Nhập thư viện datetime để xử lý ngày giờ

for i in range(tseries_raw_df.shape[0]): # Lặp qua từng dòng của DataFrame (cách này không tối ưu trong Python)
    date_time_adjust = datetime.datetime.strptime(tseries_df['published_date'].at[i], '%Y-%m-%dT%H:%M:%SZ') # Chuyển chuỗi ký tự ngày tháng sang đối tượng datetime theo định dạng ISO
    tseries_df['published_date'].at[i] = date_time_adjust # Cập nhật lại giá trị đã chuyển đổi vào DataFrame
tseries_df # Hiển thị DataFrame sau khi xử lý ngày tháng
time = [] # Khởi tạo list chứa giờ
date = [] # Khởi tạo list chứa ngày
year = [] # Khởi tạo list chứa năm
month = [] # Khởi tạo list chứa tháng
day = [] # Khởi tạo list chứa ngày trong tháng
i = 0 # Khởi tạo biến đếm (thừa vì vòng lặp for tự xử lý)
for i in range(tseries_df.shape[0]): # Lặp qua từng dòng dữ liệu
    t = tseries_df['published_date'][i].time() # Tách lấy giờ
    d = tseries_df['published_date'][i].date() # Tách lấy ngày
    y = tseries_df['published_date'][i].date().year # Tách lấy năm
    m = tseries_df['published_date'][i].date().month # Tách lấy tháng
    da = tseries_df['published_date'][i].date().day # Tách lấy ngày (số)
    time.append(t) # Thêm vào list
    date.append(d) # Thêm vào list
    year.append(y) # Thêm vào list
    month.append(m) # Thêm vào list
    day.append(da) # Thêm vào list
    i = i+1 # Tăng biến đếm (dòng này thừa)
tseries_df.drop('published_date', inplace = True, axis = 1) # Xóa cột published_date gốc
tseries_df['published_date'] = date # Tạo cột mới chứa ngày
tseries_df['published_time'] = time # Tạo cột mới chứa giờ
tseries_df['published_year'] = year # Tạo cột mới chứa năm
tseries_df['published_month'] = month # Tạo cột mới chứa tháng
tseries_df['published_day'] = day # Tạo cột mới chứa ngày trong tháng
tseries_df # Hiển thị DataFrame hoàn chỉnh

print('Number of rows = ',tseries_df.shape[0],'\nNumber of columns = ',tseries_df.shape[1],'\nSize of the dataset = ',tseries_df.size,'elements.') # In ra số dòng, số cột và tổng số phần tử
tseries_df.describe() # Hiển thị thống kê mô tả (mean, min, max...) cho các cột số

tseries_df[['views','likes', 'dislikes', 'comment_count']].sum() # Tính tổng của các cột lượt xem, like, dislike, comment

AvgLikes = tseries_df.describe()['likes']['mean'] # Lấy giá trị trung bình lượt like từ bảng thống kê
AvgDislikes = tseries_df.describe()['dislikes']['mean'] # Lấy giá trị trung bình lượt dislike
AvgViews = tseries_df.describe()['views']['mean'] # Lấy giá trị trung bình lượt xem
AvgComments = tseries_df.describe()['comment_count']['mean'] # Lấy giá trị trung bình lượt comment
print('Average number of views on video = ',AvgViews,'\nAverage number of likes on video = ',AvgLikes,'\nAverage number of dislikes on video = ',AvgDislikes,'\nAverage number of comments on video = ',AvgComments,'\n') # In các giá trị trung bình ra màn hình

import seaborn as sns # Nhập thư viện Seaborn để vẽ biểu đồ đẹp hơn
import matplotlib # Nhập thư viện Matplotlib (cấu hình chung)
import matplotlib.pyplot as plt # Nhập module pyplot để vẽ biểu đồ
%matplotlib inline # Lệnh magic của Jupyter để hiển thị biểu đồ ngay trong notebook

sns.set_style('darkgrid') # Thiết lập style nền lưới tối cho biểu đồ
matplotlib.rcParams['font.size'] = 14 # Thiết lập cỡ chữ mặc định
matplotlib.rcParams['figure.figsize'] = (12, 5) # Thiết lập kích thước biểu đồ mặc định
matplotlib.rcParams['figure.facecolor'] = '#00000000' # Thiết lập màu nền trong suốt
fig = plt.figure() # Tạo một khung hình (figure) mới
ax1 = fig.add_axes([0, 0, 0.75, 0.75], aspect=1) # Thêm trục (axis) cho biểu đồ Pie 1
pie_vars = ['Reacters','Neutral']; # Định nghĩa nhãn cho biểu đồ Pie 1
pie_values = [tseries_df['likes'].sum()+tseries_df['dislikes'].sum(),tseries_df['views'].sum()-(tseries_df['likes'].sum()+tseries_df['dislikes'].sum())] # Tính toán giá trị: Người tương tác vs Người xem trung lập
ax1.pie(pie_values,labels=pie_vars,autopct='%1.2f%%'); # Vẽ biểu đồ tròn với phần trăm
ax1.set_title('Viewers who react on video') # Đặt tiêu đề cho biểu đồ 1

ax2 = fig.add_axes([0.8, 0, 0.75, 0.75], aspect=1) # Thêm trục cho biểu đồ Pie 2 (vị trí lệch sang phải)

pie_vars = ['Likers','Dislikers','Commenters']; # Nhãn cho biểu đồ 2
pie_values = [tseries_df['likes'].sum(),tseries_df['dislikes'].sum(),tseries_df['comment_count'].sum()] # Giá trị: Like, Dislike, Comment
ax2.pie(pie_values,labels=pie_vars,autopct='%1.2f%%'); # Vẽ biểu đồ tròn 2
ax2.set_title('Type of reacters') # Đặt tiêu đề biểu đồ 2

ax3= fig.add_axes([0.4, -0.75, 0.75, 0.75], aspect=1) # Thêm trục cho biểu đồ Pie 3 (vị trí phía dưới)

pie_vars = ['Comments','Non-Commenters']; # Nhãn cho biểu đồ 3
pie_values = [tseries_df['comment_count'].sum(),tseries_df['views'].sum()-tseries_df['comment_count'].sum()] # Giá trị: Comment vs Không comment
ax3.pie(pie_values,labels=pie_vars,autopct='%1.2f%%'); # Vẽ biểu đồ tròn 3
ax3.set_title('Viewers vs total comments') # Đặt tiêu đề biểu đồ 3

plt.show() # Hiển thị tất cả biểu đồ
fig, (ax1, ax2, ax3) = plt.subplots(1, 3) # Tạo khung hình mới với 3 biểu đồ con (subplots) ngang hàng
bar_vars = ['Views','Subscribers','Likes','Dislikes','Comments']; # Nhãn trục X cho biểu đồ cột 1
bar_values = [tseries_df.describe()['views']['mean'],channel_subscribers,tseries_df.describe()['likes']['mean'],tseries_df.describe()['dislikes']['mean'],tseries_df.describe()['comment_count']['mean']] # Giá trị cho biểu đồ cột 1
ax1.bar(bar_vars,bar_values); # Vẽ biểu đồ cột
ax1.set_xticks(bar_vars) # Thiết lập vị trí nhãn trục X
ax1.set_xticklabels(bar_vars,rotation=90) # Xoay nhãn trục X 90 độ
ax1.set_title('Figure 1') # Đặt tiêu đề

bar_vars = ['Views','Likes','Dislikes','Comments']; # Nhãn trục X cho biểu đồ cột 2
bar_values = [tseries_df.describe()['views']['mean'],tseries_df.describe()['likes']['mean'],tseries_df.describe()['dislikes']['mean'],tseries_df.describe()['comment_count']['mean']] # Giá trị biểu đồ 2
ax2.bar(bar_vars,bar_values); # Vẽ biểu đồ cột 2
ax2.set_xticks(bar_vars) # Thiết lập nhãn
ax2.set_xticklabels(bar_vars,rotation=90) # Xoay nhãn
ax2.set_title('Figure 2') # Đặt tiêu đề

bar_vars = ['Likes','Dislikes','Comments']; # Nhãn trục X cho biểu đồ cột 3
bar_values = [tseries_df.describe()['likes']['mean'],tseries_df.describe()['dislikes']['mean'],tseries_df.describe()['comment_count']['mean']] # Giá trị biểu đồ 3
ax3.bar(bar_vars,bar_values); # Vẽ biểu đồ cột 3
ax3.set_xticks(bar_vars) # Thiết lập nhãn
ax3.set_xticklabels(bar_vars,rotation=90) # Xoay nhãn
ax3.set_title('Figure 3') # Đặt tiêu đề
plt.tight_layout(pad=2) # Tự động căn chỉnh khoảng cách giữa các biểu đồ cho đẹp

tseries_df.groupby('published_month')['published_month'].count() # Đếm số lượng video theo tháng xuất bản

tseries_df.groupby(tseries_df['published_month']).sum() # Tính tổng các chỉ số (view, like...) theo tháng


import sys # Nhập thư viện hệ thống

if not sys.warnoptions: # Kiểm tra tùy chọn cảnh báo
    import warnings
    warnings.simplefilter("ignore") # Bỏ qua các cảnh báo (warnings) để output sạch hơn
    
fig, (ax1, ax2, ax3, ax4) = plt.subplots(1, 4) # Tạo 4 biểu đồ con ngang hàng

sns.scatterplot(tseries_df['month'],tseries_df['views'],ax=ax1) # Vẽ biểu đồ phân tán (Scatter) giữa Tháng và View (Lưu ý: Tên cột 'month' sai, phải là 'published_month')
ax1.set_title('Figure 1',fontsize=12) # Đặt tiêu đề
ax1.set_xticks(tseries_df['month']) # Thiết lập trục X (Lỗi tên cột tương tự)
ax1.set_xticklabels(tseries_df['month'],rotation=90,fontsize=10) # Xoay nhãn trục X

sns.scatterplot(tseries_df['month'],tseries_df['likes'],ax=ax2) # Vẽ biểu đồ phân tán giữa Tháng và Like
ax2.set_title('Figure 2',fontsize=12) # Đặt tiêu đề
ax2.set_xticks(tseries_df['month']) # Thiết lập trục X
ax2.set_xticklabels(tseries_df['month'],rotation=90,fontsize=10) # Xoay nhãn

sns.scatterplot(tseries_df['month'],tseries_df['dislikes'],ax=ax3) # Vẽ biểu đồ phân tán giữa Tháng và Dislike
ax3.set_title('Figure 3',fontsize=12) # Đặt tiêu đề
ax3.set_xticks(tseries_df['month']) # Thiết lập trục X
ax3.set_xticklabels(tseries_df['month'],rotation=90,fontsize=10) # Xoay nhãn

sns.scatterplot(tseries_df['month'],tseries_df['comment_count'],ax=ax4) # Vẽ biểu đồ phân tán giữa Tháng và Comment
ax4.set_title('Figure 4',fontsize=12) # Đặt tiêu đề
ax4.set_xticks(tseries_df['month']) # Thiết lập trục X
ax4.set_xticklabels(tseries_df['month'],rotation=90,fontsize=10) # Xoay nhãn
plt.tight_layout(pad=3) # Căn chỉnh
tseries_df.groupby('published_year')['published_year'].count() # Đếm số video theo năm
tseries_df.groupby(tseries_df['published_year']).sum() # Tính tổng chỉ số theo năm
import sys # Nhập lại (thừa)

if not sys.warnoptions: # Kiểm tra cảnh báo (thừa đoạn code lặp lại)
    import warnings
    warnings.simplefilter("ignore")
    
fig, (ax1, ax2, ax3, ax4) = plt.subplots(1, 4) # Tạo 4 biểu đồ con

sns.scatterplot(tseries_df['year'],tseries_df['views'],ax=ax1) # Vẽ scatter Year vs View (Lỗi: Tên cột 'year' sai, phải là 'published_year')
ax1.set_title('Figure 1',fontsize=12) # Tiêu đề
ax1.set_xticks(tseries_df['year']) # Trục X
ax1.set_xticklabels(tseries_df['year'],rotation=90,fontsize=10) # Nhãn trục X

sns.scatterplot(tseries_df['year'],tseries_df['likes'],ax=ax2) # Vẽ scatter Year vs Like
ax2.set_title('Figure 2',fontsize=12) # Tiêu đề
ax2.set_xticks(tseries_df['year']) # Trục X
ax2.set_xticklabels(tseries_df['year'],rotation=90,fontsize=10) # Nhãn trục X

sns.scatterplot(tseries_df['year'],tseries_df['dislikes'],ax=ax3) # Vẽ scatter Year vs Dislike
ax3.set_title('Figure 3',fontsize=12) # Tiêu đề
ax3.set_xticks(tseries_df['year']) # Trục X
ax3.set_xticklabels(tseries_df['year'],rotation=90,fontsize=10) # Nhãn trục X

sns.scatterplot(tseries_df['year'],tseries_df['comment_count'],ax=ax4) # Vẽ scatter Year vs Comment
ax4.set_title('Figure 4',fontsize=12) # Tiêu đề
ax4.set_xticks(tseries_df['year']) # Trục X
ax4.set_xticklabels(tseries_df['year'],rotation=90,fontsize=10) # Nhãn trục X
plt.tight_layout(pad=3) # Căn chỉnh
tseries_df.sort_values('views', ascending=False).head(10) # Sắp xếp giảm dần theo view và lấy top 10
tseries_df.sort_values(by='views',ascending=True).head(10) # Sắp xếp tăng dần theo view và lấy bottom 10 (thấp nhất)
pd.options.display.max_colwidth = 50 # Giới hạn chiều rộng cột hiển thị là 50 ký tự
tseries_df.sort_values(by='views',ascending=False).head(1) # Lấy video có nhiều view nhất

pd.options.display.max_colwidth = 100 # Tăng giới hạn hiển thị lên 100
print(tseries_df.sort_values(by='views',ascending=False).head(1)['video_title']) # In tiêu đề video nhiều view nhất
pd.options.display.max_colwidth = 600 # Tăng giới hạn hiển thị lên 600
print(tseries_df.sort_values(by='views',ascending=False).head(1)['video_description']) # In mô tả video nhiều view nhất
pd.options.display.max_colwidth = 50 # Reset giới hạn hiển thị về 50
tseries_df.sort_values(by='published_date',ascending=False).head(10) # Top 10 video mới nhất (theo ngày)


tseries_df.sort_values(by='published_date',ascending=True).head(10) # Top 10 video cũ nhất

pd.options.display.max_colwidth = 100 # Tăng giới hạn hiển thị
tseries_df.sort_values(by='comment_count',ascending=False).head(1) # Video có nhiều comment nhất


pd.options.display.max_colwidth = 100 # Tăng giới hạn hiển thị
tseries_df.sort_values(by='dislikes',ascending=False).head(1) # Video bị dislike nhiều nhất

pd.options.display.max_colwidth = 50 # Reset giới hạn hiển thị

import jovian # Nhập thư viện Jovian (để lưu notebook lên cloud)

project_name = "youtube-channel-tseries-analysis" # Đặt tên project

jovian.commit(project=project_name, environment=None) # Commit project lên Jovian

jovian.commit(outputs=['tseries.csv']) # Commit kèm file output (Lưu ý: File tseries.csv chưa từng được tạo ra bằng lệnh save nào trong code này)