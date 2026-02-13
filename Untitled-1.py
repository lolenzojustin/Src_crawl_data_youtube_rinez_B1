# %%
import pandas as pd
import requests
import json

api_key = 'AIzaSyAQTgQEYqotLSzjYwmf8c_bgUTATdRncYI'
channel_Id = 'UCu6HtzhuJHfn1Z5GvbH8Wtg' #quanglinhvlog

# %%
# For channel's basic statistics
url1 = f"https://www.googleapis.com/youtube/v3/channels?part=statistics&key={api_key}&id={channel_Id}" #url để lấy thông tin kênh
channel_info = requests.get(url1)
json_data1 = json.loads(channel_info.text)
# print(json_data1)
json_data1

# %%
channel_subscribers = int(json_data1['items'][0]['statistics']['subscriberCount'])
channel_videos = int(json_data1['items'][0]['statistics']['videoCount'])
channel_views = int(json_data1['items'][0]['statistics']['viewCount'])
print(f'Subscribers: {channel_subscribers}, Videos: {channel_videos}, Views: {channel_views}')

# %%
# limit = 15 # how many pages of information you want
# video_Ids = []
# nextPageToken ="" # used here to get page with unrepeated content, for 0th iteration let it be null
# for i in range(limit):
#     url = f"https://www.googleapis.com/youtube/v3/search?key={api_key}&part=snippet&channelId={channel_Id}&type=video&maxResults=50&pageToken={nextPageToken}"

#     data = json.loads(requests.get(url).text)
#     for item in data['items']: 
#         video_Id = item['id']['videoId']
#         video_Ids.append(video_Id)  # Storing video Ids for extracting videos information
#         print("nextPageToken is:", nextPageToken)
#     nextPageToken = data['nextPageToken'] # to collect videos from the next page
# video_Ids

# %%
# 1. Điền thông tin của bạn
# api_key = "AIzaSy..." # Thay bằng API Key của bạn
# channel_Id = "UCu..." # Thay bằng ID kênh bạn muốn lấy
limit = 5 # Số trang muốn lấy

video_Ids = []
nextPageToken = "" 

print("Đang bắt đầu lấy dữ liệu...")

for i in range(limit):
    # Tạo đường dẫn (URL)
    url = f"https://www.googleapis.com/youtube/v3/search?key={api_key}&part=snippet&channelId={channel_Id}&type=video&maxResults=50&pageToken={nextPageToken}"
    
    response = requests.get(url)
    data = json.loads(response.text)
    
    # --- PHẦN QUAN TRỌNG: KIỂM TRA LỖI TỪ GOOGLE ---
    # Nếu Google trả về lỗi (hết tiền, sai key, v.v...), code sẽ báo và dừng ngay
    if 'error' in data:
        print(f"❌ CÓ LỖI XẢY RA Ở TRANG {i+1}:")
        print(data['error']['message'])
        break
    # -----------------------------------------------

    # 2. Lấy ID video (Vòng lặp con)
    # Dùng .get('items', []) để tránh lỗi nếu danh sách rỗng
    items = data.get('items', [])
    if not items:
        print("⚠️ Không tìm thấy video nào trong trang này.")
    
    for item in items: 
        try:
            video_Id = item['id']['videoId']
            video_Ids.append(video_Id)
        except KeyError:
            continue # Bỏ qua nếu có video lỗi
    
    # 3. Chuyển sang trang tiếp theo
    if 'nextPageToken' in data:
        nextPageToken = data['nextPageToken']
        print(f"✅ Xong trang {i+1}. Đã lấy được {len(video_Ids)} video tổng cộng.")
    else:
        print("🏁 Đã hết video! Dừng lại.")
        break

# In kết quả cuối cùng
print("-" * 30)
print(f"TỔNG CỘNG: {len(video_Ids)} video.")


