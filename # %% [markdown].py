
import pandas as pd

import requests

import json



api_key = 'AIzaSyCfHzaPBTIRq7h3dZ-2Q76WiQBOEOiYnm0' # Replace this key with your API key


channel_Id = 'UC1ES33pJVEseeqrQFD2CWOA' 


url1 = f"https://www.googleapis.com/youtube/v3/channels?part=statistics&key={api_key}&id={channel_Id}"
channel_info = requests.get(url1)
json_data1 = json.loads(channel_info.text)
json_data1


channel_subscribers = int(json_data1['items'][0]['statistics']['subscriberCount']);
channel_videos = int(json_data1['items'][0]['statistics']['videoCount']);

print('Total Subsribers = ',channel_subscribers,'\nTotal videos on this channel = ',channel_videos)


limit = 15 
video_Ids = []
nextPageToken ="" 
for i in range(limit):
    url = f"https://www.googleapis.com/youtube/v3/search?key={api_key}&part=snippet&channelId={channel_Id}&maxResults=50&pageToken={nextPageToken}"
    data = json.loads(requests.get(url).text)
for item in data['items']: 
    video_Id = item['id']['videoId']
    video_Ids.append(video_Id)  # Storing video Ids for extracting videos information
nextPageToken = data['nextPageToken'] # to collect videos from the next page

data_df = pd.DataFrame(columns=['video_id','channel_id','published_date',
                             'video_title','video_description',
                             'likes','dislikes','views','comment_count'])
data_df.head()
for i,video_Id in enumerate(video_Ids):
    url = f"https://www.googleapis.com/youtube/v3/videos?part=statistics,snippet&key={api_key}&id={video_Id}"
    data = json.loads(requests.get(url).text)
    channel_id = data['items'][0]['snippet']['channelId']      
    published_date = data['items'][0]['snippet']['publishedAt']    
    video_title =  data['items'][0]['snippet']['title']     
    video_description = data['items'][0]['snippet']['description']
    likes =  data["items"][0]["statistics"]["likeCount"]
    dislikes = data["items"][0]["statistics"]["dislikeCount"]
    views = data["items"][0]["statistics"]["viewCount"]
    comment_count = data["items"][0]["statistics"]['commentCount']
    row = [video_Id,channel_id,published_date,
           video_title,video_description,
           likes,dislikes,views,comment_count]
    data_df.loc[i]=row


import os
os.listdir() 




tseries_raw_df = pd.read_csv('tseries.csv')
tseries_raw_df
tseries_df = tseries_raw_df.drop(['channel_id', 'video_id'], axis =1, inplace = False)
tseries_df
import datetime

for i in range(tseries_raw_df.shape[0]):
    date_time_adjust = datetime.datetime.strptime(tseries_df['published_date'].at[i], '%Y-%m-%dT%H:%M:%SZ')
    tseries_df['published_date'].at[i] = date_time_adjust
tseries_df
time = []
date = []
year = []
month = []
day = []
i = 0
for i in range(tseries_df.shape[0]):
    t = tseries_df['published_date'][i].time()
    d = tseries_df['published_date'][i].date()
    y = tseries_df['published_date'][i].date().year
    m = tseries_df['published_date'][i].date().month
    da = tseries_df['published_date'][i].date().day
    time.append(t)
    date.append(d)
    year.append(y)
    month.append(m)
    day.append(da)
    i = i+1 
tseries_df.drop('published_date', inplace = True, axis = 1)
tseries_df['published_date'] = date
tseries_df['published_time'] = time
tseries_df['published_year'] = year
tseries_df['published_month'] = month
tseries_df['published_day'] = day
tseries_df

print('Number of rows = ',tseries_df.shape[0],'\nNumber of columns = ',tseries_df.shape[1],'\nSize of the dataset = ',tseries_df.size,'elements.')
tseries_df.describe()

tseries_df[['views','likes', 'dislikes', 'comment_count']].sum()

AvgLikes = tseries_df.describe()['likes']['mean']
AvgDislikes = tseries_df.describe()['dislikes']['mean']
AvgViews = tseries_df.describe()['views']['mean']
AvgComments = tseries_df.describe()['comment_count']['mean']
print('Average number of views on video = ',AvgViews,'\nAverage number of likes on video = ',AvgLikes,'\nAverage number of dislikes on video = ',AvgDislikes,'\nAverage number of comments on video = ',AvgComments,'\n')

import seaborn as sns

import matplotlib

import matplotlib.pyplot as plt
%matplotlib inline

sns.set_style('darkgrid')
matplotlib.rcParams['font.size'] = 14
matplotlib.rcParams['figure.figsize'] = (12, 5)
matplotlib.rcParams['figure.facecolor'] = '#00000000'
fig = plt.figure()
ax1 = fig.add_axes([0, 0, 0.75, 0.75], aspect=1)
pie_vars = ['Reacters','Neutral'];
pie_values = [tseries_df['likes'].sum()+tseries_df['dislikes'].sum(),tseries_df['views'].sum()-(tseries_df['likes'].sum()+tseries_df['dislikes'].sum())]
ax1.pie(pie_values,labels=pie_vars,autopct='%1.2f%%');
ax1.set_title('Viewers who react on video')

ax2 = fig.add_axes([0.8, 0, 0.75, 0.75], aspect=1)

pie_vars = ['Likers','Dislikers','Commenters'];
pie_values = [tseries_df['likes'].sum(),tseries_df['dislikes'].sum(),tseries_df['comment_count'].sum()]
ax2.pie(pie_values,labels=pie_vars,autopct='%1.2f%%');
ax2.set_title('Type of reacters')

ax3= fig.add_axes([0.4, -0.75, 0.75, 0.75], aspect=1)

pie_vars = ['Comments','Non-Commenters'];
pie_values = [tseries_df['comment_count'].sum(),tseries_df['views'].sum()-tseries_df['comment_count'].sum()]
ax3.pie(pie_values,labels=pie_vars,autopct='%1.2f%%');
ax3.set_title('Viewers vs total comments')

plt.show()
fig, (ax1, ax2, ax3) = plt.subplots(1, 3)
bar_vars = ['Views','Subscribers','Likes','Dislikes','Comments'];
bar_values = [tseries_df.describe()['views']['mean'],channel_subscribers,tseries_df.describe()['likes']['mean'],tseries_df.describe()['dislikes']['mean'],tseries_df.describe()['comment_count']['mean']]
ax1.bar(bar_vars,bar_values);
ax1.set_xticks(bar_vars)
ax1.set_xticklabels(bar_vars,rotation=90)
ax1.set_title('Figure 1')

bar_vars = ['Views','Likes','Dislikes','Comments'];
bar_values = [tseries_df.describe()['views']['mean'],tseries_df.describe()['likes']['mean'],tseries_df.describe()['dislikes']['mean'],tseries_df.describe()['comment_count']['mean']]
ax2.bar(bar_vars,bar_values);
ax2.set_xticks(bar_vars)
ax2.set_xticklabels(bar_vars,rotation=90)
ax2.set_title('Figure 2')

bar_vars = ['Likes','Dislikes','Comments'];
bar_values = [tseries_df.describe()['likes']['mean'],tseries_df.describe()['dislikes']['mean'],tseries_df.describe()['comment_count']['mean']]
ax3.bar(bar_vars,bar_values);
ax3.set_xticks(bar_vars)
ax3.set_xticklabels(bar_vars,rotation=90)
ax3.set_title('Figure 3')
plt.tight_layout(pad=2)

tseries_df.groupby('published_month')['published_month'].count()

tseries_df.groupby(tseries_df['published_month']).sum()


import sys

if not sys.warnoptions:
    import warnings
    warnings.simplefilter("ignore")
    
fig, (ax1, ax2, ax3, ax4) = plt.subplots(1, 4)

sns.scatterplot(tseries_df['month'],tseries_df['views'],ax=ax1)
ax1.set_title('Figure 1',fontsize=12)
ax1.set_xticks(tseries_df['month'])
ax1.set_xticklabels(tseries_df['month'],rotation=90,fontsize=10)

sns.scatterplot(tseries_df['month'],tseries_df['likes'],ax=ax2)
ax2.set_title('Figure 2',fontsize=12)
ax2.set_xticks(tseries_df['month'])
ax2.set_xticklabels(tseries_df['month'],rotation=90,fontsize=10)

sns.scatterplot(tseries_df['month'],tseries_df['dislikes'],ax=ax3)
ax3.set_title('Figure 3',fontsize=12)
ax3.set_xticks(tseries_df['month'])
ax3.set_xticklabels(tseries_df['month'],rotation=90,fontsize=10)

sns.scatterplot(tseries_df['month'],tseries_df['comment_count'],ax=ax4)
ax4.set_title('Figure 4',fontsize=12)
ax4.set_xticks(tseries_df['month'])
ax4.set_xticklabels(tseries_df['month'],rotation=90,fontsize=10)
plt.tight_layout(pad=3)
tseries_df.groupby('published_year')['published_year'].count()
tseries_df.groupby(tseries_df['published_year']).sum()
import sys

if not sys.warnoptions:
    import warnings
    warnings.simplefilter("ignore")
    
fig, (ax1, ax2, ax3, ax4) = plt.subplots(1, 4)

sns.scatterplot(tseries_df['year'],tseries_df['views'],ax=ax1)
ax1.set_title('Figure 1',fontsize=12)
ax1.set_xticks(tseries_df['year'])
ax1.set_xticklabels(tseries_df['year'],rotation=90,fontsize=10)

sns.scatterplot(tseries_df['year'],tseries_df['likes'],ax=ax2)
ax2.set_title('Figure 2',fontsize=12)
ax2.set_xticks(tseries_df['year'])
ax2.set_xticklabels(tseries_df['year'],rotation=90,fontsize=10)

sns.scatterplot(tseries_df['year'],tseries_df['dislikes'],ax=ax3)
ax3.set_title('Figure 3',fontsize=12)
ax3.set_xticks(tseries_df['year'])
ax3.set_xticklabels(tseries_df['year'],rotation=90,fontsize=10)

sns.scatterplot(tseries_df['year'],tseries_df['comment_count'],ax=ax4)
ax4.set_title('Figure 4',fontsize=12)
ax4.set_xticks(tseries_df['year'])
ax4.set_xticklabels(tseries_df['year'],rotation=90,fontsize=10)
plt.tight_layout(pad=3)
tseries_df.sort_values('views', ascending=False).head(10)
tseries_df.sort_values(by='views',ascending=True).head(10)
pd.options.display.max_colwidth = 50
tseries_df.sort_values(by='views',ascending=False).head(1)

pd.options.display.max_colwidth = 100
print(tseries_df.sort_values(by='views',ascending=False).head(1)['video_title'])
pd.options.display.max_colwidth = 600 
print(tseries_df.sort_values(by='views',ascending=False).head(1)['video_description'])
pd.options.display.max_colwidth = 50
tseries_df.sort_values(by='published_date',ascending=False).head(10)


tseries_df.sort_values(by='published_date',ascending=True).head(10)

pd.options.display.max_colwidth = 100
tseries_df.sort_values(by='comment_count',ascending=False).head(1)


pd.options.display.max_colwidth = 100
tseries_df.sort_values(by='dislikes',ascending=False).head(1)

pd.options.display.max_colwidth = 50

import jovian

project_name = "youtube-channel-tseries-analysis"

jovian.commit(project=project_name, environment=None)

jovian.commit(outputs=['tseries.csv'])
