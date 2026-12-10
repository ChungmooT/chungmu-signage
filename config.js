// 입간판 화면 설정 — 바꿀 일이 있으면 이 파일만 고치면 됩니다.
window.SIGNAGE_CONFIG = {
  // 배너 일정 데이터 주소 (Apps Script 웹앱 /exec 주소). 비워두면 banners.json 파일을 사용합니다.
  bannerApi: 'https://script.google.com/macros/s/AKfycbzoAc9KhGyqlTI3koZmXUCMTlg8oo9CvkJ7LTC8tlBfym_Uu4iOVcQl1Kg28A9Tg3cnDw/exec',

  // 배너 데이터를 다시 확인하는 간격 (분)
  refreshMinutes: 1,

  // 같은 날 배너가 여러 장일 때 한 장당 보여주는 시간 (초)
  bannerSeconds: 10,

  // 운영 종료 후 배너를 더 보여주는 시간 (분). 종료 14:00 + 60분 → 15:00에 상시 화면으로 전환
  bannerGraceMinutes: 60,

  // 상시 화면 구성
  topImage: 'assets/top.jpg',       // 위 이미지 (1080×384)
  bottomImage: 'assets/bottom.jpg', // 아래 이미지 (1080×364)
  video: 'assets/promo.mp4',        // 가운데 홍보영상

  // 영상 맞춤 방식: 'contain' = 전체가 보이게(위아래 검은 여백), 'cover' = 꽉 채우게(좌우가 잘림), 'blur' = 전체가 보이고 여백은 흐린 영상으로 채움
  videoFit: 'blur',

  // 영상 확대 배율 (1 = 원래 크기, 1.2 = 20% 확대 → 좌우가 잘리고 위아래 여백이 줄어듦)
  videoZoom: 1.0,

  // 영상 세로 늘리기 배율 (1 = 원래 비율, 1.15 = 세로로 15% 늘림. 1.2 넘으면 왜곡이 눈에 띔)
  videoStretchY: 1.15,

  // 매일 이 시각(0~23시)에 페이지를 새로 불러옵니다 (화면 업데이트·메모리 정리용)
  dailyReloadHour: 4
};
