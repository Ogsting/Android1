<script>
export default {
  // 应用级生命周期：整个 App 只执行一次 onLaunch，前后台切换触发 onShow/onHide
  onLaunch() {
    console.log('[App] onLaunch')
  },
  onShow() {
    console.log('[App] onShow')
  },
  onHide() {
    console.log('[App] onHide')
  }
}
</script>

<style>
page {
  background-color: #f5f6f8;
  font-size: 28rpx;
  color: #222;
}
</style>
