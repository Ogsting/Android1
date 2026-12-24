<template>
  <view class="page">
    <!-- 登录状态记忆：uni.setStorageSync 存用户信息 -->
    <view class="card">
      <view v-if="user" class="user">
        <text class="avatar">{{ user.name.slice(0, 1) }}</text>
        <view class="user-info">
          <text class="user-name">{{ user.name }}</text>
          <text class="user-sub">登录时间 {{ user.time }}</text>
        </view>
        <button size="mini" @click="logout">退出</button>
      </view>
      <view v-else class="user">
        <text class="avatar">?</text>
        <view class="user-info">
          <text class="user-name">未登录</text>
          <text class="user-sub">登录状态会存在本地，重启后仍在</text>
        </view>
        <button size="mini" type="primary" @click="login">登录</button>
      </view>
    </view>

    <!-- 搜索历史 -->
    <view class="card">
      <view class="card-title">搜索历史</view>
      <view v-if="history.length" class="chips">
        <text class="chip" v-for="(h, i) in history" :key="i">{{ h }}</text>
      </view>
      <text v-else class="hint">暂无搜索历史</text>
      <button v-if="history.length" size="mini" type="warn" class="btn-clear" @click="clearHistory">清空历史</button>
    </view>

    <!-- 四种路由 API 与事件通道演示 -->
    <view class="card">
      <view class="card-title">路由 API 演示</view>
      <view class="route-row">
        <button size="mini" type="primary" @click="goNavigateTo">navigateTo</button>
        <button size="mini" @click="goRedirectTo">redirectTo</button>
      </view>
      <view class="route-row">
        <button size="mini" @click="goSwitchTab">switchTab</button>
        <button size="mini" @click="goRelaunch">reLaunch</button>
      </view>
      <view class="route-row">
        <button size="mini" type="primary" @click="goWithEvent">EventChannel 传事件</button>
      </view>
    </view>
  </view>
</template>

<script>
const USER_KEY = 'login_user'
const HISTORY_KEY = 'search_history'

export default {
  data() {
    return { user: null, history: [] }
  },
  onShow() {
    console.log('[mine] onShow')
    // 进入页面就从本地存储恢复登录状态与搜索历史
    this.user = uni.getStorageSync(USER_KEY) || null
    this.history = uni.getStorageSync(HISTORY_KEY) || []
  },
  methods: {
    login() {
      // 各端 toLocaleString() 结果不一样：Android WebView 会输出
      // "Fri Dec 25 2026 00:12:34 GMT+0800 (CST)"，这里统一格式化为 yyyy-MM-dd HH:mm:ss
      const d = new Date()
      const p = (n) => (n < 10 ? '0' + n : '' + n)
      const time = `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} `
        + `${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`
      const u = { name: '实验用户', time }
      uni.setStorageSync(USER_KEY, u)
      this.user = u
    },
    logout() {
      uni.removeStorageSync(USER_KEY)
      this.user = null
    },
    clearHistory() {
      uni.removeStorageSync(HISTORY_KEY)
      this.history = []
    },
    // navigateTo：保留当前页，入栈
    goNavigateTo() {
      uni.navigateTo({ url: '/pages/detail/detail?id=2' })
    },
    // redirectTo：关闭当前页再打开新页，不能打开 tabBar 页
    goRedirectTo() {
      uni.redirectTo({ url: '/pages/detail/detail?id=2' })
    },
    // switchTab：只能打开 tabBar 页，且会关闭所有非 tabBar 页
    goSwitchTab() {
      uni.switchTab({ url: '/pages/index/index' })
    },
    // reLaunch：关闭所有页面，打开任意页（需覆盖 tabBar 场景）
    goRelaunch() {
      uni.reLaunch({ url: '/pages/index/index' })
    },
    // EventChannel：打开详情页时携带一个事件通道
    goWithEvent() {
      uni.navigateTo({
        url: '/pages/detail/detail?id=1',
        events: {
          helloFromMine: (data) => console.log('[mine] 收到详情页回传', data)
        },
        success: (res) => {
          res.eventChannel.emit('helloFromMine', { from: 'mine', at: Date.now() })
        }
      })
    }
  }
}
</script>

<style scoped>
.page {
  padding: 24rpx;
}
.card {
  background: #fff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
}
.card-title {
  font-size: 28rpx;
  font-weight: 600;
  margin-bottom: 16rpx;
}
.user {
  display: flex;
  align-items: center;
}
.avatar {
  width: 80rpx;
  height: 80rpx;
  line-height: 80rpx;
  text-align: center;
  border-radius: 50%;
  background: #3F51B5;
  color: #fff;
  font-size: 34rpx;
  margin-right: 20rpx;
}
.user-info {
  flex: 1;
}
.user-name {
  display: block;
  font-size: 30rpx;
  font-weight: 600;
}
.user-sub {
  display: block;
  font-size: 22rpx;
  color: #888;
  margin-top: 4rpx;
}
.chips {
  display: flex;
  flex-wrap: wrap;
}
.chip {
  font-size: 24rpx;
  background: #eef1ff;
  color: #3F51B5;
  padding: 6rpx 18rpx;
  border-radius: 24rpx;
  margin: 0 12rpx 12rpx 0;
}
.hint {
  font-size: 24rpx;
  color: #999;
}
.btn-clear {
  margin-top: 12rpx;
}
.route-row {
  display: flex;
  gap: 16rpx;
  margin-bottom: 16rpx;
}
</style>
