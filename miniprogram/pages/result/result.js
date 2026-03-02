// pages/result/result.js
Page({
  data: {
    imagePath: '',
    cards: [],
    processTime: 0,
    stats: []
  },

  /**
   * 生命周期函数--监听页面加载
   */
  onLoad(options) {
    const data = JSON.parse(decodeURIComponent(options.data))
    const imagePath = options.image

    // 计算统计信息
    const stats = this.calculateStats(data.cards)

    // 转换置信度为百分比
    const cards = data.cards.map(card => ({
      ...card,
      confidence: Math.round(card.confidence * 100)
    }))

    this.setData({
      imagePath,
      cards,
      processTime: data.process_time,
      stats
    })
  },

  /**
   * 计算统计信息
   */
  calculateStats(cards) {
    // 花色统计
    const suitCount = { s: 0, h: 0, c: 0, d: 0 }
    // 点数统计
    const rankCount = {}

    cards.forEach(card => {
      suitCount[card.suit]++
      rankCount[card.rank] = (rankCount[card.rank] || 0) + 1
    })

    const suitMap = {
      s: '黑桃',
      h: '红心',
      c: '梅花',
      d: '方块'
    }

    const stats = []

    // 添加花色统计
    for (const [suit, count] of Object.entries(suitCount)) {
      if (count > 0) {
        stats.push({
          name: suitMap[suit],
          count: count
        })
      }
    }

    return stats
  },

  /**
   * 复制结果到剪贴板
   */
  copyResult() {
    const text = this.data.cards
      .map(card => `${card.index}. ${card.symbol} (${card.name})`)
      .join('\n')

    wx.setClipboardData({
      data: text,
      success: () => {
        wx.showToast({
          title: '已复制到剪贴板',
          icon: 'success'
        })
      }
    })
  },

  /**
   * 返回首页继续识别
   */
  goBack() {
    wx.navigateBack()
  }
})
