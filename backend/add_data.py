"""
批量添加音乐数据脚本
使用方法: python add_data.py
"""
import requests
import json

API_BASE = 'http://localhost:5000/api/admin'

# 更多华语歌手数据
artists_data = [
    {'name': '陈奕迅', 'avatar': '', 'bio': '香港流行男歌手，华语乐坛天王', 'country': '中国香港'},
    {'name': '李荣浩', 'avatar': '', 'bio': '中国内地创作型歌手', 'country': '中国'},
    {'name': '毛不易', 'avatar': '', 'bio': '中国内地男歌手，明日之子冠军', 'country': '中国'},
    {'name': '薛之谦', 'avatar': '', 'bio': '中国内地流行乐男歌手', 'country': '中国'},
    {'name': '周深', 'avatar': '', 'bio': '中国内地男歌手，音域宽广', 'country': '中国'},
    {'name': '张杰', 'avatar': '', 'bio': '中国内地流行男歌手', 'country': '中国'},
    {'name': '华晨宇', 'avatar': '', 'bio': '中国内地男歌手，快乐男声冠军', 'country': '中国'},
    {'name': '许嵩', 'avatar': '', 'bio': '中国内地创作型歌手', 'country': '中国'},
    {'name': '汪苏泷', 'avatar': '', 'bio': '中国内地男歌手', 'country': '中国'},
    {'name': '张碧晨', 'avatar': '', 'bio': '中国内地女歌手', 'country': '中国'}
]

# 专辑数据（需要先添加歌手获取ID）
albums_data = [
    {'title': 'U-87', 'artist_id': 6, 'cover': '', 'release_date': '2005-06-07', 'description': '陈奕迅经典专辑'},
    {'title': '模特', 'artist_id': 7, 'cover': '', 'release_date': '2015-09-17', 'description': '李荣浩第三张专辑'},
    {'title': '平凡的一天', 'artist_id': 8, 'cover': '', 'release_date': '2018-05-31', 'description': '毛不易首张专辑'},
    {'title': '意外', 'artist_id': 9, 'cover': '', 'release_date': '2013-11-11', 'description': '薛之谦第三张专辑'},
    {'title': '深的深', 'artist_id': 10, 'cover': '', 'release_date': '2021-01-20', 'description': '周深首张专辑'}
]

# 歌曲数据
songs_data = [
    {'title': '十年', 'album_id': 6, 'artist_id': 6, 'duration': 230, 'genre': '流行', 'play_count': 8000000},
    {'title': '富士山下', 'album_id': 6, 'artist_id': 6, 'duration': 269, 'genre': '流行', 'play_count': 7500000},
    {'title': '模特', 'album_id': 7, 'artist_id': 7, 'duration': 245, 'genre': '流行', 'play_count': 6000000},
    {'title': '李白', 'album_id': 7, 'artist_id': 7, 'duration': 261, 'genre': '流行', 'play_count': 5500000},
    {'title': '消愁', 'album_id': 8, 'artist_id': 8, 'duration': 264, 'genre': '民谣', 'play_count': 9000000},
    {'title': '像我这样的人', 'album_id': 8, 'artist_id': 8, 'duration': 257, 'genre': '民谣', 'play_count': 7000000},
    {'title': '演员', 'album_id': 9, 'artist_id': 9, 'duration': 263, 'genre': '流行', 'play_count': 10000000},
    {'title': '丑八怪', 'album_id': 9, 'artist_id': 9, 'duration': 267, 'genre': '流行', 'play_count': 8500000},
    {'title': '大鱼', 'album_id': 10, 'artist_id': 10, 'duration': 285, 'genre': '流行', 'play_count': 12000000},
    {'title': '光亮', 'album_id': 10, 'artist_id': 10, 'duration': 243, 'genre': '流行', 'play_count': 6500000}
]

def add_artists():
    """添加歌手"""
    print("正在添加歌手...")
    response = requests.post(f'{API_BASE}/batch/artists', json={'artists': artists_data})
    if response.status_code == 201:
        print(f"✓ {response.json()['message']}")
    else:
        print(f"✗ 添加失败: {response.json()['message']}")

def add_albums():
    """添加专辑"""
    print("正在添加专辑...")
    response = requests.post(f'{API_BASE}/batch/albums', json={'albums': albums_data})
    if response.status_code == 201:
        print(f"✓ {response.json()['message']}")
    else:
        print(f"✗ 添加失败: {response.json()['message']}")

def add_songs():
    """添加歌曲"""
    print("正在添加歌曲...")
    response = requests.post(f'{API_BASE}/batch/songs', json={'songs': songs_data})
    if response.status_code == 201:
        print(f"✓ {response.json()['message']}")
    else:
        print(f"✗ 添加失败: {response.json()['message']}")

def show_stats():
    """显示统计信息"""
    print("\n系统统计:")
    response = requests.get(f'{API_BASE}/stats')
    if response.status_code == 200:
        stats = response.json()['data']
        print(f"  歌手: {stats['artists']} 位")
        print(f"  专辑: {stats['albums']} 张")
        print(f"  歌曲: {stats['songs']} 首")
        print(f"  用户: {stats['users']} 人")

if __name__ == '__main__':
    print("="*50)
    print("音乐管理系统 - 批量添加数据")
    print("="*50)

    try:
        add_artists()
        add_albums()
        add_songs()
        show_stats()
        print("\n✓ 数据添加完成！")
    except Exception as e:
        print(f"\n✗ 错误: {e}")
