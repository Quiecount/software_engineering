<template>
  <div class="empty">
    <el-icon :size="44" color="#c0c4cc"><Box /></el-icon>
    <p>{{ text || '暂无数据' }}</p>
  </div>
</template>

<script setup>
defineProps({
  text: { type: String, default: '' }
})
</script>

<style scoped>
.empty {
  text-align: center;
  padding: 40px 0;
  color: #909399;
  font-size: 14px;
}

.empty p {
  margin-top: 8px;
}
</style>
