<template>
  <view class="page">
    <view v-if="!list.length" class="empty">还没有收藏，去资讯页点开一条试试</view>

    <view v-for="item in list" :key="item.empId" class="item" @click="openDetail(item)">
      <view class="item-main">
        <text class="item-title">{{ item.empName }}</text>
        <text class="item-sub">{{ item.dept }} · {{ item.post }}</text>
      </view>
      <text class="remove" @click.stop="remove(item)">取消</text>
    </view>

    <button class="clear" v-if="list.length" size="mini" @click="clearAll">清空收藏</button>
  </view>
</template>

<script>
const FAV_KEY = 'fav_emps'

export default {
  data() {
    return { list: [] }
  },
  onShow() {
    console.log('[favorite] onShow')
    this.list = uni.getStorageSync(FAV_KEY) || []
  },
  methods: {
    openDetail(item) {
      uni.navigateTo({ url: '/pages/detail/detail?id=' + item.empId })
    },
    remove(item) {
      this.list = this.list.filter((x) => x.empId !== item.empId)
      uni.setStorageSync(FAV_KEY, this.list)
    },
    clearAll() {
      this.list = []
      uni.removeStorageSync(FAV_KEY)
    }
  }
}
</script>

<style scoped>
.page {
  padding: 24rpx;
}
.empty {
  text-align: center;
  color: #888;
  padding: 100rpx 0;
}
.item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #fff;
  border-radius: 14rpx;
  padding: 22rpx 24rpx;
  margin-bottom: 14rpx;
}
.item-title {
  display: block;
  font-size: 30rpx;
  font-weight: 600;
}
.item-sub {
  display: block;
  font-size: 24rpx;
  color: #888;
  margin-top: 6rpx;
}
.remove {
  color: #d33;
  font-size: 26rpx;
}
.clear {
  margin-top: 24rpx;
}
</style>
