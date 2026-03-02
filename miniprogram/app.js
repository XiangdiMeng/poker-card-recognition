// app.js
App({
  globalData: {
    // 后端API地址 - 请根据实际部署修改
    apiUrl: 'http://localhost:8000',

    // 识别历史
    history: []
  },

  onLaunch() {
    console.log('扑克牌识别小程序启动')
  }
})
