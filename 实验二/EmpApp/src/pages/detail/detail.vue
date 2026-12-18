<template>
  <view class="page">
    <view v-if="detail" class="card">
      <view class="row"><text class="label">姓名</text><text class="value">{{ detail.empName }}</text></view>
      <view class="row"><text class="label">性别</text><text class="value">{{ detail.gender }}</text></view>
      <view class="row"><text class="label">部门</text><text class="value">{{ detail.dept }}</text></view>
      <view class="row"><text class="label">岗位</text><text class="value">{{ detail.post }}</text></view>
      <view class="row"><text class="label">薪资</text><text class="value">{{ detail.salary }}</text></view>
      <view class="row"><text class="label">入职日期</text><text class="value">{{ detail.hireDate }}</text></view>
      <view class="row"><text class="label">状态</text><text class="value">{{ detail.status === 1 ? '在职' : '离职' }}</text></view>
    </view>
    <view v-else-if="errorMsg" class="empty">{{ errorMsg }}</view>
    <view v-else class="empty">加载中…</view>

    <view class="actions">
      <button type="primary" @click="toggleFav">{{ isFav ? '取消收藏' : '收藏' }}</button>
      <button @click="goBack">返回</button>
    </view>
  </view>
</template>

<script>
import { fetchEmpDetail } from '@/utils/request.js'

const FAV_KEY = 'fav_emps'

export default {
  data() {
    return { empId: 0, detail: null, isFav: false, errorMsg: '', events: null }
  },
  onLoad(options) {
    console.log('[detail] onLoad options=', options)
    this.empId = Number(options.id || 0)
    // EventChannel：uni.navigateTo 时通过 events 传过来的通道
    this.events = this.getOpenerEventChannel()
    if (this.events && this.events.on) {
      this.events.on('helloFromMine', (data) => console.log('[detail] 收到来源页事件:', data))
    }
    this.loadDetail()
    this.refreshFav()
  },
  onShow() {
    console.log('[detail] onShow')
  },
  onReady() {
    console.log('[detail] onReady')
  },
  methods: {
    loadDetail() {
      if (!this.empId) {
        this.errorMsg = '缺少参数 id'
        return
      }
      fetchEmpDetail(this.empId)
        .then((res) => {
          if (res && res.code === 0) this.detail = res.data
          else this.errorMsg = (res && res.msg) || '未找到该员工'
        })
        .catch(() => {
          this.errorMsg = '加载失败：后端可能未启动'
        })
    },
    refreshFav() {
      const favs = uni.getStorageSync(FAV_KEY) || []
      this.isFav = favs.some((x) => x.empId === this.empId)
    },
    toggleFav() {
      let favs = uni.getStorageSync(FAV_KEY) || []
      if (this.isFav) {
        favs = favs.filter((x) => x.empId !== this.empId)
      } else if (this.detail) {
        favs.unshift({
          empId: this.detail.empId,
          empName: this.detail.empName,
          dept: this.detail.dept,
          post: this.detail.post
        })
      }
      uni.setStorageSync(FAV_KEY, favs)
      this.isFav = !this.isFav
      uni.showToast({ title: this.isFav ? '已收藏' : '已取消收藏', icon: 'none' })
      // 通知打开本页的来源页刷新收藏状态
      if (this.events && this.events.emit) this.events.emit('favChanged', { empId: this.empId, fav: this.isFav })
    },
    goBack() {
      uni.navigateBack()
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
  padding: 8rpx 24rpx;
}
.row {
  display: flex;
  justify-content: space-between;
  padding: 22rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}
.row:last-child {
  border-bottom: none;
}
.label {
  color: #888;
  font-size: 26rpx;
}
.value {
  font-size: 28rpx;
}
.actions {
  margin-top: 32rpx;
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}
.empty {
  text-align: center;
  color: #888;
  padding: 80rpx 0;
}
</style>
