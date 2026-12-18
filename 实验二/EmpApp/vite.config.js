import { defineConfig } from 'vite'
import uni from '@dcloudio/vite-plugin-uni'

// uni-app 的 Vite 插件会接管 .vue 与 pages.json 的编译
export default defineConfig({
  plugins: [uni()],
  server: {
    watch: {
      // 截图脚本与产物不参与热更新监听：
      // 否则在 Windows 上写入临时文件会触发 EBUSY，把 dev server 带崩
      ignored: ['**/scripts/**', '**/screenshots/**', '**/unpackage/**']
    }
  }
})
