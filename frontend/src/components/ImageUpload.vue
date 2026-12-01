<template>
  <div class="upload-wrap">
    <el-upload
      :file-list="fileList"
      list-type="picture-card"
      :auto-upload="false"
      accept="image/*"
      :limit="limit"
      :on-change="handleChange"
      :on-remove="handleChange"
      :on-exceed="() => ElMessage.warning(`最多上传${limit}张图片`)"
    >
      <el-icon><Plus /></el-icon>
    </el-upload>
    <div class="text-muted tip">{{ tip || `支持 png/jpg 等格式，最多 ${limit} 张，单张不超过 5MB` }}</div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus'

const props = defineProps({
  modelValue: { type: Array, default: () => [] },
  limit: { type: Number, default: 3 },
  tip: { type: String, default: '' }
})
const emit = defineEmits(['update:modelValue'])

const fileList = ref([])

watch(
  () => props.modelValue,
  (val) => {
    fileList.value = val
  },
  { immediate: true }
)

function handleChange(file, files) {
  if (file.raw && file.raw.size > 5 * 1024 * 1024) {
    ElMessage.error('单张图片不能超过5MB')
    files.splice(files.indexOf(file), 1)
  }
  fileList.value = files
  emit('update:modelValue', files)
}
</script>

<style scoped>
.tip {
  margin-top: 6px;
}
</style>
