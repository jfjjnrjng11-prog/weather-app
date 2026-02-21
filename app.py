import streamlit as st
import requests
import pandas as pd
from streamlit_js_eval import get_geolocation
import json

# 페이지 설정
st.set_page_config(
    page_title="🌍 세계 날씨",
    page_icon="🌤️",
    layout="wide"
)

# CSS 스타일링
st.markdown("""
<style>
    .main {
        background: #87CEEB;
    }
    .weather-card {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 20px;
        padding: 30px;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
        backdrop-filter: blur(4px);
        border: 1px solid rgba(255, 255, 255, 0.18);
        margin: 20px 0;
    }
    .temp-display {
        font-size: 72px;
        font-weight: bold;
        text-align: center;
        margin: 20px 0;
        color: #000000;
    }
    .location-name {
        font-size: 36px;
        font-weight: bold;
        text-align: center;
        color: #000000;
    }
    .weather-condition {
        font-size: 28px;
        text-align: center;
        color: #000000;
        margin: 10px 0;
    }
    .info-box {
        background: rgba(255, 255, 255, 0.9);
        color: #000000;
        border-radius: 15px;
        padding: 20px;
        margin: 10px 0;
        text-align: center;
        border: 2px solid #4682B4;
    }
    .info-label {
        font-size: 14px;
        color: #000000;
    }
    .info-value {
        font-size: 24px;
        font-weight: bold;
        margin-top: 5px;
        color: #000000;
    }
    .moon-container {
        text-align: center;
        margin: 20px 0;
    }
    .map-container {
        background: white;
        border-radius: 20px;
        padding: 20px;
        margin: 20px 0;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
    }
    .country-section {
        background: rgba(255, 255, 255, 0.2);
        border-radius: 15px;
        padding: 20px;
        margin: 15px 0;
    }
    .country-title {
        color: #000000;
        font-size: 24px;
        font-weight: bold;
        margin-bottom: 15px;
    }
    h1, h2, h3, p {
        color: #000000 !important;
    }
</style>
""", unsafe_allow_html=True)

# 전 세계 국가와 주요 도시 데이터
WORLD_CITIES = {
    "🇰🇷 대한민국": {
        "capital": "서울",
        "cities": {
            "서울": {"lat": 37.5665, "lon": 126.9780},
            "부산": {"lat": 35.1796, "lon": 129.0756},
            "인천": {"lat": 37.4563, "lon": 126.7052},
            "대구": {"lat": 35.8714, "lon": 128.6014},
            "대전": {"lat": 36.3504, "lon": 127.3845},
            "광주": {"lat": 35.1595, "lon": 126.8526},
            "울산": {"lat": 35.5384, "lon": 129.3114},
            "제주": {"lat": 33.4996, "lon": 126.5312},
        }
    },
    "🇯🇵 일본": {
        "capital": "도쿄",
        "cities": {
            "도쿄": {"lat": 35.6762, "lon": 139.6503},
            "오사카": {"lat": 34.6937, "lon": 135.5023},
            "교토": {"lat": 35.0116, "lon": 135.7681},
            "후쿠오카": {"lat": 33.5904, "lon": 130.4017},
            "삿포로": {"lat": 43.0642, "lon": 141.3469},
            "나고야": {"lat": 35.1815, "lon": 136.9066},
            "요코하마": {"lat": 35.4437, "lon": 139.6380},
        }
    },
    "🇨🇳 중국": {
        "capital": "베이징",
        "cities": {
            "베이징": {"lat": 39.9042, "lon": 116.4074},
            "상하이": {"lat": 31.2304, "lon": 121.4737},
            "광저우": {"lat": 23.1291, "lon": 113.2644},
            "선전": {"lat": 22.5431, "lon": 114.0579},
            "청두": {"lat": 30.5728, "lon": 104.0668},
            "항저우": {"lat": 30.2741, "lon": 120.1551},
        }
    },
    "🇺🇸 미국": {
        "capital": "뉴욕",
        "cities": {
            "뉴욕": {"lat": 40.7128, "lon": -74.0060},
            "로스앤젤레스": {"lat": 34.0522, "lon": -118.2437},
            "시카고": {"lat": 41.8781, "lon": -87.6298},
            "샌프란시스코": {"lat": 37.7749, "lon": -122.4194},
            "라스베이거스": {"lat": 36.1699, "lon": -115.1398},
            "마이애미": {"lat": 25.7617, "lon": -80.1918},
            "시애틀": {"lat": 47.6062, "lon": -122.3321},
            "보스턴": {"lat": 42.3601, "lon": -71.0589},
        }
    },
    "🇬🇧 영국": {
        "capital": "런던",
        "cities": {
            "런던": {"lat": 51.5074, "lon": -0.1278},
            "맨체스터": {"lat": 53.4808, "lon": -2.2426},
            "에든버러": {"lat": 55.9533, "lon": -3.1883},
            "리버풀": {"lat": 53.4084, "lon": -2.9916},
            "버밍엄": {"lat": 52.4862, "lon": -1.8904},
        }
    },
    "🇫🇷 프랑스": {
        "capital": "파리",
        "cities": {
            "파리": {"lat": 48.8566, "lon": 2.3522},
            "마르세유": {"lat": 43.2965, "lon": 5.3698},
            "리옹": {"lat": 45.7640, "lon": 4.8357},
            "니스": {"lat": 43.7102, "lon": 7.2620},
            "보르도": {"lat": 44.8378, "lon": -0.5792},
        }
    },
    "🇩🇪 독일": {
        "capital": "베를린",
        "cities": {
            "베를린": {"lat": 52.5200, "lon": 13.4050},
            "뮌헨": {"lat": 48.1351, "lon": 11.5820},
            "프랑크푸르트": {"lat": 50.1109, "lon": 8.6821},
            "함부르크": {"lat": 53.5511, "lon": 9.9937},
            "쾰른": {"lat": 50.9375, "lon": 6.9603},
        }
    },
    "🇮🇹 이탈리아": {
        "capital": "로마",
        "cities": {
            "로마": {"lat": 41.9028, "lon": 12.4964},
            "밀라노": {"lat": 45.4642, "lon": 9.1900},
            "베니스": {"lat": 45.4408, "lon": 12.3155},
            "피렌체": {"lat": 43.7696, "lon": 11.2558},
            "나폴리": {"lat": 40.8518, "lon": 14.2681},
        }
    },
    "🇪🇸 스페인": {
        "capital": "마드리드",
        "cities": {
            "마드리드": {"lat": 40.4168, "lon": -3.7038},
            "바르셀로나": {"lat": 41.3851, "lon": 2.1734},
            "발렌시아": {"lat": 39.4699, "lon": -0.3763},
            "세비야": {"lat": 37.3891, "lon": -5.9845},
        }
    },
    "🇷🇺 러시아": {
        "capital": "모스크바",
        "cities": {
            "모스크바": {"lat": 55.7558, "lon": 37.6173},
            "상트페테르부르크": {"lat": 59.9343, "lon": 30.3351},
            "블라디보스토크": {"lat": 43.1150, "lon": 131.8855},
        }
    },
    "🇦🇺 호주": {
        "capital": "시드니",
        "cities": {
            "시드니": {"lat": -33.8688, "lon": 151.2093},
            "멜버른": {"lat": -37.8136, "lon": 144.9631},
            "브리즈번": {"lat": -27.4698, "lon": 153.0251},
            "퍼스": {"lat": -31.9505, "lon": 115.8605},
        }
    },
    "🇨🇦 캐나다": {
        "capital": "토론토",
        "cities": {
            "토론토": {"lat": 43.6532, "lon": -79.3832},
            "밴쿠버": {"lat": 49.2827, "lon": -123.1207},
            "몬트리올": {"lat": 45.5017, "lon": -73.5673},
        }
    },
    "🇧🇷 브라질": {
        "capital": "상파울루",
        "cities": {
            "상파울루": {"lat": -23.5505, "lon": -46.6333},
            "리우데자네이루": {"lat": -22.9068, "lon": -43.1729},
            "브라질리아": {"lat": -15.8267, "lon": -47.9218},
        }
    },
    "🇲🇽 멕시코": {
        "capital": "멕시코시티",
        "cities": {
            "멕시코시티": {"lat": 19.4326, "lon": -99.1332},
            "과달라하라": {"lat": 20.6597, "lon": -103.3496},
            "칸쿤": {"lat": 21.1619, "lon": -86.8515},
        }
    },
    "🇦🇷 아르헨티나": {
        "capital": "부에노스아이레스",
        "cities": {
            "부에노스아이레스": {"lat": -34.6037, "lon": -58.3816},
        }
    },
    "🇿🇦 남아프리카공화국": {
        "capital": "케이프타운",
        "cities": {
            "케이프타운": {"lat": -33.9249, "lon": 18.4241},
            "요하네스버그": {"lat": -26.2041, "lon": 28.0473},
        }
    },
    "🇦🇪 UAE": {
        "capital": "두바이",
        "cities": {
            "두바이": {"lat": 25.2048, "lon": 55.2708},
            "아부다비": {"lat": 24.4539, "lon": 54.3773},
        }
    },
    "🇸🇦 사우디아라비아": {
        "capital": "리야드",
        "cities": {
            "리야드": {"lat": 24.7136, "lon": 46.6753},
            "제다": {"lat": 21.4858, "lon": 39.1925},
        }
    },
    "🇹🇷 터키": {
        "capital": "이스탄불",
        "cities": {
            "이스탄불": {"lat": 41.0082, "lon": 28.9784},
            "앙카라": {"lat": 39.9334, "lon": 32.8597},
        }
    },
    "🇬🇷 그리스": {
        "capital": "아테네",
        "cities": {
            "아테네": {"lat": 37.9838, "lon": 23.7275},
        }
    },
    "🇪🇬 이집트": {
        "capital": "카이로",
        "cities": {
            "카이로": {"lat": 30.0444, "lon": 31.2357},
        }
    },
    "🇹🇭 태국": {
        "capital": "방콕",
        "cities": {
            "방콕": {"lat": 13.7563, "lon": 100.5018},
            "치앙마이": {"lat": 18.7883, "lon": 98.9853},
            "푸켓": {"lat": 7.8804, "lon": 98.3923},
        }
    },
    "🇻🇳 베트남": {
        "capital": "하노이",
        "cities": {
            "하노이": {"lat": 21.0285, "lon": 105.8542},
            "호치민": {"lat": 10.8231, "lon": 106.6297},
            "다낭": {"lat": 16.0544, "lon": 108.2022},
        }
    },
    "🇸🇬 싱가포르": {
        "capital": "싱가포르",
        "cities": {
            "싱가포르": {"lat": 1.3521, "lon": 103.8198},
        }
    },
    "🇲🇾 말레이시아": {
        "capital": "쿠알라룸푸르",
        "cities": {
            "쿠알라룸푸르": {"lat": 3.1390, "lon": 101.6869},
        }
    },
    "🇮🇩 인도네시아": {
        "capital": "자카르타",
        "cities": {
            "자카르타": {"lat": -6.2088, "lon": 106.8456},
            "발리": {"lat": -8.3405, "lon": 115.0920},
        }
    },
    "🇵🇭 필리핀": {
        "capital": "마닐라",
        "cities": {
            "마닐라": {"lat": 14.5995, "lon": 120.9842},
        }
    },
    "🇮🇳 인도": {
        "capital": "뉴델리",
        "cities": {
            "뉴델리": {"lat": 28.6139, "lon": 77.2090},
            "뭄바이": {"lat": 19.0760, "lon": 72.8777},
            "방갈로르": {"lat": 12.9716, "lon": 77.5946},
        }
    },
    "🇳🇿 뉴질랜드": {
        "capital": "오클랜드",
        "cities": {
            "오클랜드": {"lat": -36.8485, "lon": 174.7633},
            "웰링턴": {"lat": -41.2865, "lon": 174.7762},
        }
    },
    "🇨🇭 스위스": {
        "capital": "취리히",
        "cities": {
            "취리히": {"lat": 47.3769, "lon": 8.5417},
            "제네바": {"lat": 46.2044, "lon": 6.1432},
        }
    },
    "🇳🇱 네덜란드": {
        "capital": "암스테르담",
        "cities": {
            "암스테르담": {"lat": 52.3676, "lon": 4.9041},
        }
    },
    "🇧🇪 벨기에": {
        "capital": "브뤼셀",
        "cities": {
            "브뤼셀": {"lat": 50.8503, "lon": 4.3517},
        }
    },
    "🇦🇹 오스트리아": {
        "capital": "빈",
        "cities": {
            "빈": {"lat": 48.2082, "lon": 16.3738},
        }
    },
    "🇵🇹 포르투갈": {
        "capital": "리스본",
        "cities": {
            "리스본": {"lat": 38.7223, "lon": -9.1393},
        }
    },
    "🇸🇪 스웨덴": {
        "capital": "스톡홀름",
        "cities": {
            "스톡홀름": {"lat": 59.3293, "lon": 18.0686},
        }
    },
    "🇳🇴 노르웨이": {
        "capital": "오슬로",
        "cities": {
            "오슬로": {"lat": 59.9139, "lon": 10.7522},
        }
    },
    "🇩🇰 덴마크": {
        "capital": "코펜하겐",
        "cities": {
            "코펜하겐": {"lat": 55.6761, "lon": 12.5683},
        }
    },
    "🇫🇮 핀란드": {
        "capital": "헬싱키",
        "cities": {
            "헬싱키": {"lat": 60.1695, "lon": 24.9354},
        }
    },
    "🇵🇱 폴란드": {
        "capital": "바르샤바",
        "cities": {
            "바르샤바": {"lat": 52.2297, "lon": 21.0122},
        }
    },
    "🇨🇿 체코": {
        "capital": "프라하",
        "cities": {
            "프라하": {"lat": 50.0755, "lon": 14.4378},
        }
    },
}

# 한글-영어 국가명 매핑
COUNTRY_NAME_MAP = {
    "대한민국": "South Korea",
    "한국": "South Korea",
    "서울": "Seoul",
    "부산": "Busan",
    "인천": "Incheon",
    "대구": "Daegu",
    "대전": "Daejeon",
    "광주": "Gwangju",
    "울산": "Ulsan",
    "제주": "Jeju",
    "일본": "Japan",
    "도쿄": "Tokyo",
    "오사카": "Osaka",
    "교토": "Kyoto",
    "중국": "China",
    "베이징": "Beijing",
    "상하이": "Shanghai",
    "미국": "United States",
    "뉴욕": "New York",
    "로스앤젤레스": "Los Angeles",
    "영국": "United Kingdom",
    "런던": "London",
    "프랑스": "France",
    "파리": "Paris",
    "독일": "Germany",
    "베를린": "Berlin",
    "이탈리아": "Italy",
    "로마": "Rome",
    "스페인": "Spain",
    "마드리드": "Madrid",
    "바르셀로나": "Barcelona",
    "러시아": "Russia",
    "모스크바": "Moscow",
    "호주": "Australia",
    "시드니": "Sydney",
    "캐나다": "Canada",
    "토론토": "Toronto",
    "브라질": "Brazil",
    "상파울루": "Sao Paulo",
    "멕시코": "Mexico",
    "아르헨티나": "Argentina",
    "남아프리카공화국": "South Africa",
    "두바이": "Dubai",
    "사우디아라비아": "Saudi Arabia",
    "터키": "Turkey",
    "이스탄불": "Istanbul",
    "그리스": "Greece",
    "아테네": "Athens",
    "이집트": "Egypt",
    "카이로": "Cairo",
    "태국": "Thailand",
    "방콕": "Bangkok",
    "베트남": "Vietnam",
    "하노이": "Hanoi",
    "호치민": "Ho Chi Minh",
    "싱가포르": "Singapore",
    "말레이시아": "Malaysia",
    "인도네시아": "Indonesia",
    "자카르타": "Jakarta",
    "발리": "Bali",
    "필리핀": "Philippines",
    "마닐라": "Manila",
    "인도": "India",
    "뭄바이": "Mumbai",
    "뉴질랜드": "New Zealand",
    "스위스": "Switzerland",
    "네덜란드": "Netherlands",
    "벨기에": "Belgium",
    "오스트리아": "Austria",
    "포르투갈": "Portugal",
    "스웨덴": "Sweden",
    "노르웨이": "Norway",
    "덴마크": "Denmark",
    "핀란드": "Finland",
    "폴란드": "Poland",
    "체코": "Czech Republic",
}

# WeatherAPI 함수들
def get_weather_by_city(city):
    api_key = st.secrets["WEATHER_API_KEY"]
    url = f"http://api.weatherapi.com/v1/forecast.json?key={api_key}&q={city}&days=1&aqi=yes"
    response = requests.get(url)
    return response.json()

def get_weather_by_coords(lat, lon):
    api_key = st.secrets["WEATHER_API_KEY"]
    url = f"http://api.weatherapi.com/v1/forecast.json?key={api_key}&q={lat},{lon}&days=1&aqi=yes"
    response = requests.get(url)
    return response.json()

def get_weather_emoji(condition_text):
    condition_lower = condition_text.lower()
    if 'sunny' in condition_lower or 'clear' in condition_lower:
        return '☀️'
    elif 'partly cloudy' in condition_lower:
        return '⛅'
    elif 'cloudy' in condition_lower or 'overcast' in condition_lower:
        return '☁️'
    elif 'rain' in condition_lower or 'drizzle' in condition_lower:
        return '☔'
    elif 'snow' in condition_lower:
        return '☃️'
    elif 'thunder' in condition_lower or 'storm' in condition_lower:
        return '⛈️'
    elif 'fog' in condition_lower or 'mist' in condition_lower:
        return '🌫️'
    else:
        return '🌤️'

def get_temp_color(temp):
    if temp >= 30:
        return '#ff4757'
    elif temp >= 20:
        return '#ffa502'
    elif temp >= 10:
        return '#2ed573'
    else:
        return '#1e90ff'

def get_temp_message(temp):
    if temp >= 35:
        return "너무 더워요! 🥵"
    elif temp >= 30:
        return "더운 날씨네요! 😅"
    elif temp >= 20:
        return "따뜻한 날씨예요! 😊"
    elif temp >= 10:
        return "시원한 날씨네요! 😌"
    elif temp >= 0:
        return "쌀쌀해요! 🧥"
    else:
        return "추워요! 🥶"

def draw_moon_phase(phase):
    moon_phases = {
        'New Moon': '🌑',
        'Waxing Crescent': '🌒',
        'First Quarter': '🌓',
        'Waxing Gibbous': '🌔',
        'Full Moon': '🌕',
        'Waning Gibbous': '🌖',
        'Last Quarter': '🌗',
        'Waning Crescent': '🌘'
    }
    return moon_phases.get(phase, '🌙')

def display_weather_info(data, display_city_name=None):
    location = data['location']
    current = data['current']
    forecast = data['forecast']['forecastday'][0]
    astro = forecast['astro']
    
    # 표시할 도시 이름 결정
    # display_city_name이 None이면 API의 자세한 위치 사용 (GPS용)
    # display_city_name이 있으면 그것 사용 (버튼 클릭용)
    if display_city_name:
        city_name = display_city_name
    else:
        # GPS의 경우 region(구/도)과 name(동/리)을 조합하여 자세히 표시
        region = location.get('region', '')
        name = location.get('name', '')
        
        if region and name and region != name:
            # 지역과 이름이 다르면 둘 다 표시
            city_name = f"{region}, {name}"
        elif name:
            city_name = name
        elif region:
            city_name = region
        else:
            city_name = location.get('name', 'Unknown')
    
    country_name = location['country']
    
    # 위치 정보
    st.markdown(f"""
    <div class="weather-card">
        <div class="location-name">📍 {city_name}, {country_name}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # 메인 날씨 카드
    emoji = get_weather_emoji(current['condition']['text'])
    temp_color = get_temp_color(current['temp_c'])
    temp_message = get_temp_message(current['temp_c'])
    
    st.markdown(f"""
    <div class="weather-card">
        <div style="text-align: center; font-size: 120px;">{emoji}</div>
        <div class="temp-display">{current['temp_c']:.1f}°C</div>
        <div class="weather-condition">{current['condition']['text']}</div>
        <div style="text-align: center; font-size: 24px; margin-top: 10px; color: #000000;">{temp_message}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # 상세 정보 그리드
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="info-box">
            <div class="info-label">💧 습도</div>
            <div class="info-value">{current['humidity']}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="info-box">
            <div class="info-label">🌡️ 체감온도</div>
            <div class="info-value">{current['feelslike_c']:.1f}°C</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="info-box">
            <div class="info-label">☀️ 자외선</div>
            <div class="info-value">{current['uv']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="info-box">
            <div class="info-label">💨 풍속</div>
            <div class="info-value">{current['wind_kph']} km/h</div>
        </div>
        """, unsafe_allow_html=True)
    
    # 미세먼지 정보
    if 'air_quality' in current:
        aqi = current['air_quality']
        pm25 = aqi.get('pm2_5', 0)
        pm10 = aqi.get('pm10', 0)
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
            <div class="info-box">
                <div class="info-label">🌫️ PM2.5</div>
                <div class="info-value">{pm25:.1f} μg/m³</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="info-box">
                <div class="info-label">🌫️ PM10</div>
                <div class="info-value">{pm10:.1f} μg/m³</div>
            </div>
            """, unsafe_allow_html=True)
    
    # 달의 모양
    moon_emoji = draw_moon_phase(astro['moon_phase'])
    st.markdown(f"""
    <div class="weather-card moon-container">
        <h3 style="color: #000000;">🌙 오늘 밤 달의 모양</h3>
        <div style="font-size: 100px; margin: 20px 0;">{moon_emoji}</div>
        <div style="font-size: 20px; color: #000000;">{astro['moon_phase']}</div>
    </div>
    """, unsafe_allow_html=True)

# 메인 앱
st.markdown("<h1 style='text-align: center; color: #000000;'>🌍 세계 날씨</h1>", unsafe_allow_html=True)

# 검색창
search_city = st.text_input("🔍 도시 또는 국가 이름을 검색하세요 (영어 또는 한글)", placeholder="예: Seoul, Paris, New York, 서울, 파리, 대한민국")

# GPS 버튼
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    if st.button("📍 내 위치(GPS)로 날씨 보기", use_container_width=True):
        location = get_geolocation()
        if location:
            st.session_state['gps_location'] = location
            st.session_state['show_gps'] = True  # GPS 표시 플래그
            # GPS 사용 시 검색 결과와 클릭 결과 초기화
            if 'selected_city_data' in st.session_state:
                del st.session_state['selected_city_data']
            if 'search_result_data' in st.session_state:
                del st.session_state['search_result_data']
            if 'selected_city_name' in st.session_state:
                del st.session_state['selected_city_name']
            if 'search_city_name' in st.session_state:
                del st.session_state['search_city_name']
            st.rerun()
        else:
            st.warning("⚠️ GPS 권한을 허용해주세요. 브라우저 설정에서 위치 권한을 확인하세요.")

# 검색 실행
if search_city:
    # 한글인 경우 영어로 변환
    search_query = COUNTRY_NAME_MAP.get(search_city, search_city)
    data = get_weather_by_city(search_query)
    if 'error' not in data:
        st.session_state['search_result_data'] = data
        st.session_state['search_city_name'] = search_city  # 검색한 도시 이름 저장
        # 검색 시 클릭 결과와 GPS 결과 초기화
        if 'selected_city_data' in st.session_state:
            del st.session_state['selected_city_data']
        if 'selected_city_name' in st.session_state:
            del st.session_state['selected_city_name']
        if 'show_gps' in st.session_state:
            del st.session_state['show_gps']  # GPS 숨기기
    else:
        st.error("⚠️ 도시를 찾을 수 없습니다. 정확한 도시 이름을 입력해주세요.")
        if 'search_result_data' in st.session_state:
            del st.session_state['search_result_data']

# GPS 위치로 날씨 표시 (GPS 버튼 눌렀을 때만)
if 'show_gps' in st.session_state and st.session_state.get('show_gps', False):
    if 'gps_location' in st.session_state and st.session_state['gps_location']:
        loc = st.session_state['gps_location']
        if 'coords' in loc:
            lat = loc['coords']['latitude']
            lon = loc['coords']['longitude']
            data = get_weather_by_coords(lat, lon)
            if 'error' not in data:
                st.markdown("<h2 style='text-align: center; color: #000000;'>📍 내 위치의 날씨</h2>", unsafe_allow_html=True)
                # GPS는 API에서 반환한 자세한 위치 사용 (동네/구/시까지)
                display_weather_info(data, None)
            else:
                st.error("⚠️ GPS 위치의 날씨 정보를 가져올 수 없습니다.")

# 검색 결과 표시 (검색했을 때만, GPS 없을 때만)
if 'search_result_data' in st.session_state and search_city and not st.session_state.get('show_gps', False):
    display_name = st.session_state.get('search_city_name', search_city)
    display_weather_info(st.session_state['search_result_data'], display_name)

# 클릭한 도시 날씨 표시 (검색 안 했고 GPS 안 켰을 때만)
if 'selected_city_data' in st.session_state and not search_city and not st.session_state.get('show_gps', False):
    st.markdown("<hr style='border: 2px solid #000000; margin: 40px 0;'>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align: center; color: #000000;'>📊 선택한 도시의 날씨</h2>", unsafe_allow_html=True)
    selected_name = st.session_state.get('selected_city_name', None)
    display_weather_info(st.session_state['selected_city_data'], selected_name)
    st.markdown("<hr style='border: 2px solid #000000; margin: 40px 0;'>", unsafe_allow_html=True)

# 전 세계 도시 지도
st.markdown("<h2 style='text-align: center; color: #000000; margin-top: 50px;'>🗺️ 전 세계 주요 도시 날씨</h2>", unsafe_allow_html=True)

# 국가별로 도시 표시
for country, country_data in WORLD_CITIES.items():
    st.markdown(f"<div class='country-section'>", unsafe_allow_html=True)
    
    # 국가 이름을 버튼으로 만들기
    col_country, col_space = st.columns([3, 7])
    with col_country:
        capital = country_data['capital']
        capital_coords = country_data['cities'][capital]
        if st.button(f"🌐 {country}", key=f"country_{country}", use_container_width=True):
            data = get_weather_by_coords(capital_coords['lat'], capital_coords['lon'])
            if 'error' not in data:
                st.session_state['selected_city_data'] = data
                st.session_state['selected_city_name'] = capital  # 수도 이름 저장
                # 클릭 시 검색 결과와 GPS 결과 초기화
                if 'search_result_data' in st.session_state:
                    del st.session_state['search_result_data']
                if 'search_city_name' in st.session_state:
                    del st.session_state['search_city_name']
                if 'show_gps' in st.session_state:
                    del st.session_state['show_gps']  # GPS 숨기기
                st.rerun()
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # 도시 버튼을 5개씩 나열
    cities = country_data['cities']
    city_list = list(cities.items())
    for i in range(0, len(city_list), 5):
        cols = st.columns(5)
        for j, (city_name, coords) in enumerate(city_list[i:i+5]):
            with cols[j]:
                if st.button(f"{city_name}", key=f"{country}_{city_name}", use_container_width=True):
                    data = get_weather_by_coords(coords['lat'], coords['lon'])
                    if 'error' not in data:
                        st.session_state['selected_city_data'] = data
                        st.session_state['selected_city_name'] = city_name  # 도시 이름 저장
                        # 클릭 시 검색 결과와 GPS 결과 초기화
                        if 'search_result_data' in st.session_state:
                            del st.session_state['search_result_data']
                        if 'search_city_name' in st.session_state:
                            del st.session_state['search_city_name']
                        if 'show_gps' in st.session_state:
                            del st.session_state['show_gps']  # GPS 숨기기
                        st.rerun()

# 푸터
st.markdown("""
<div style='text-align: center; color: #000000; margin-top: 50px; padding: 20px;'>
    <p>🌤️ Powered by WeatherAPI.com</p>
    <p>전 세계 {0}개 국가, {1}개 도시 지원</p>
    <p>Made with ❤️ using Streamlit</p>
</div>
""".format(len(WORLD_CITIES), sum(len(country_data['cities']) for country_data in WORLD_CITIES.values())), unsafe_allow_html=True)