// pages/index/index.js
const app = getApp()

Page({
  data: {
    imagePath: null,
    recognizing: false
  },

  /**
   * 从相册选择图片
   */
  chooseImage() {
    wx.chooseImage({
      count: 1,
      sizeType: ['compressed'],
      sourceType: ['album'],
      success: (res) => {
        this.setData({
          imagePath: res.tempFilePaths[0]
        })
      },
      fail: (err) => {
        console.error('选择图片失败', err)
        wx.showToast({
          title: '选择图片失败',
          icon: 'none'
        })
      }
    })
  },

  /**
   * 拍照
   */
  takePhoto() {
    wx.chooseImage({
      count: 1,
      sizeType: ['compressed'],
      sourceType: ['camera'],
      success: (res) => {
        this.setData({
          imagePath: res.tempFilePaths[0]
        })
      },
      fail: (err) => {
        console.error('拍照失败', err)
        wx.showToast({
          title: '拍照失败',
          icon: 'none'
        })
      }
    })
  },

  /**
   * 开始识别
   */
  recognize() {
    if (!this.data.imagePath) {
      wx.showToast({
        title: '请先选择图片',
        icon: 'none'
      })
      return
    }

    this.setData({ recognizing: true })

    // 上传图片并识别
    wx.uploadFile({
      url: `${app.globalData.apiUrl}/api/detect`,
      filePath: this.data.imagePath,
      name: 'file',
      success: (res) => {
        if (res.statusCode === 200) {
          const data = JSON.parse(res.data)
          if (data.success) {
            // 跳转到结果页
            wx.navigateTo({
              url: `/pages/result/result?data=${encodeURIComponent(JSON.stringify(data))}&image=${this.data.imagePath}`
            })
          } else {
            wx.showToast({
              title: data.error || '识别失败',
              icon: 'none',
              duration: 3000
            })
          }
        } else {
          wx.showToast({
            title: '服务器错误',
            icon: 'none'
          })
        }
      },
      fail: (err) => {
        console.error('识别失败', err)
        wx.showToast({
          title: '网络错误，请检查服务器连接',
          icon: 'none',
          duration: 3000
        })
      },
      complete: () => {
        this.setData({ recognizing: false })
      }
    })
  }
})
