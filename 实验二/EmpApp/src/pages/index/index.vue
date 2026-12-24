<template>
  <!-- 三段式 Flex 布局：顶部搜索栏 + 中部滚动列表 + 底部操作栏 -->
  <view class="page">
    <!-- 1. 顶部搜索栏 -->
    <view class="header">
      <input
        class="search"
        v-model="keyword"
        placeholder="输入姓名搜索（如 张）"
        confirm-type="search"
        @confirm="doSearch"
      />
      <button class="btn-search" size="mini" type="primary" @click="doSearch">搜索</button>
    </view>

    <!-- 搜索历史：横向 scroll-view + Flex 换行 -->
    <scroll-view v-if="history.length" class="history" scroll-x="true">
      <view class="history-row">
        <text class="history-label">最近搜索：</text>
        <text class="chip" v-for="(h, i) in history" :key="i" @click="useHistory(h)">{{ h }}</text>
        <text class="chip-clear" @click="clearHistory">清空</text>
      </view>
    </scroll-view>

    <!-- 2. 中部列表 -->
    <view class="list">
      <view v-if="errorMsg" class="empty">
        <text class="empty-text">{{ errorMsg }}</text>
        <button size="mini" type="primary" @click="reload">重试</button>
      </view>

      <view v-else-if="!list.length && !loading" class="empty">
        <text class="empty-text">暂无数据</text>
      </view>

      <view v-for="(item, idx) in list" :key="item.empId" class="item" @click="openDetail(item)">
        <view class="item-main">
          <text class="item-title">{{ item.empName }}</text>
          <text class="item-sub">{{ item.dept }} · {{ item.post }}</text>
        </view>
        <text class="item-salary">{{ item.salary }}</text>
      </view>

      <view v-if="loading" class="loading"><text>加载中…</text></view>
      <view v-else-if="list.length && !hasMore" class="loading"><text>—— 没有更多了 ——</text></view>
    </view>

    <!-- 3. 底部操作栏 -->
    <view class="footer">
      <text class="footer-info">共 {{ total }} 条 · 已显示 {{ list.length }} 条</text>
      <button class="btn-more" size="mini" :disabled="loading || !hasMore" @click="loadMore">
        {{ hasMore ? '加载更多' : '已到底' }}
      </button>
    </view>
  </view>
</template>

<script>
import { fetchEmpPage } from '@/utils/request.js'

const FAV_KEY = 'fav_emps'
const HISTORY_KEY = 'search_history'

export default {
  data() {
    return {
      keyword: '',
      list: [],
      page: 1,
      size: 5,
      total: 0,
      loading: false,
      errorMsg: '',
      history: []
    }
  },
  computed: {
    hasMore() {
      return this.list.length < this.total
    }
  },
  onLoad() {
    console.log('[index] onLoad')
    this.history = uni.getStorageSync(HISTORY_KEY) || []
    this.load(1, true)
  },
  onShow() {
    console.log('[index] onShow')
  },
  onReady() {
    console.log('[index] onReady')
  },
  onHide() {
    console.log('[index] onHide')
  },
  onUnload() {
    console.log('[index] onUnload')
  },
  // 下拉刷新（页面级，pages.json 里已开启 enablePullDownRefresh）
  onPullDownRefresh() {
    console.log('[index] onPullDownRefresh')
    this.load(1, true).finally(() => uni.stopPullDownRefresh())
  },
  // 触底加载（页面级）
  onReachBottom() {
    console.log('[index] onReachBottom')
    if (this.hasMore && !this.loading) this.loadMore()
  },
  methods: {
    /** 加载一页；reset=true 表示从第一页重新加载 */
    load(page, reset) {
      this.loading = true
      this.errorMsg = ''
      const kw = (this.keyword || '').trim()
      return fetchEmpPage(page, this.size, kw)
        .then((res) => {
          this.total = res.total || 0
          this.page = page
          if (reset) this.list = res.list || []
          else this.list = this.list.concat(res.list || [])
        })
        .catch(() => {
          // 不要写死 localhost：App 端 baseUrl 是 10.0.2.2，只有 H5 才是 localhost
          this.errorMsg = '加载失败：请确认后端已启动（8080 端口）'
        })
        .finally(() => {
          this.loading = false
        })
    },
    loadMore() {
      if (!this.hasMore || this.loading) return
      this.load(this.page + 1, false)
    },
    reload() {
      this.load(1, true)
    },
    doSearch() {
      const kw = (this.keyword || '').trim()
      if (kw) {
        // 搜索历史：去重后插到最前面，最多保留 5 条，落本地存储
        const h = this.history.filter((x) => x !== kw)
        h.unshift(kw)
        this.history = h.slice(0, 5)
        uni.setStorageSync(HISTORY_KEY, this.history)
      }
      this.load(1, true)
    },
    useHistory(h) {
      this.keyword = h
      this.load(1, true)
    },
    clearHistory() {
      this.history = []
      uni.removeStorageSync(HISTORY_KEY)
    },
    openDetail(item) {
      // 保留当前页跳转，详情页可返回
      uni.navigateTo({ url: '/pages/detail/detail?id=' + item.empId })
    }
  }
}
</script>

<style scoped>
.page {
  display: flex;
  flex-direction: column;
  /* 扣掉 tabBar 的高度（uni-app 提供 --window-bottom 变量），
     否则 100vh 会把底部操作栏挤到屏幕外 */
  height: calc(100vh - var(--window-bottom));
}
.header {
  display: flex;
  align-items: center;
  padding: 16rpx 20rpx;
  background: #fff;
}
.search {
  flex: 1;
  height: 68rpx;
  padding: 0 24rpx;
  background: #f2f3f5;
  border-radius: 34rpx;
  font-size: 26rpx;
}
.btn-search {
  margin-left: 16rpx;
}
.history {
  background: #fff;
  white-space: nowrap;
  padding: 0 20rpx 16rpx;
}
.history-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
}
.history-label {
  font-size: 24rpx;
  color: #888;
  margin-right: 8rpx;
}
.chip {
  font-size: 24rpx;
  color: #3F51B5;
  background: #eef1ff;
  padding: 6rpx 18rpx;
  border-radius: 24rpx;
  margin: 6rpx 10rpx 6rpx 0;
}
.chip-clear {
  font-size: 24rpx;
  color: #999;
  margin-left: 8rpx;
}
.list {
  flex: 1;
  overflow-y: auto;
  padding: 16rpx 20rpx;
}
/* #ifdef H5 */
.list {
  /* H5 下滚动条更宽，留一点右边距 */
  padding-right: 24rpx;
}
/* #endif */
.item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #fff;
  border-radius: 14rpx;
  padding: 22rpx 24rpx;
  margin-bottom: 14rpx;
}
.item-main {
  flex: 1;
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
.item-salary {
  font-size: 26rpx;
  color: #3F51B5;
}
.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 80rpx 0;
}
.empty-text {
  font-size: 26rpx;
  color: #888;
  margin-bottom: 16rpx;
}
.loading {
  text-align: center;
  font-size: 24rpx;
  color: #999;
  padding: 16rpx 0;
}
.footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14rpx 24rpx;
  background: #fff;
  border-top: 1rpx solid #eee;
}
.footer-info {
  font-size: 24rpx;
  color: #888;
}
</style>
