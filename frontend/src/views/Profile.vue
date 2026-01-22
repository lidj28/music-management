<template>
  <div class="profile-page">
    <el-card class="profile-card">
      <template #header>
        <div class="card-header">
          <span>👤 个人信息</span>
        </div>
      </template>

      <div class="user-info">
        <div class="avatar-section">
          <el-avatar :size="80">{{ userStore.user?.username?.charAt(0) || '?' }}</el-avatar>
          <h2>{{ userStore.user?.username }}</h2>
          <el-tag v-if="userStore.user?.is_admin" type="danger">管理员</el-tag>
          <el-tag v-else type="info">普通用户</el-tag>
        </div>

        <el-descriptions :column="1" border>
          <el-descriptions-item label="用户ID">{{ userStore.user?.id }}</el-descriptions-item>
          <el-descriptions-item label="用户名">{{ userStore.user?.username }}</el-descriptions-item>
          <el-descriptions-item label="邮箱">{{ userStore.user?.email || '未设置' }}</el-descriptions-item>
          <el-descriptions-item label="注册时间">{{ formatTime(userStore.user?.created_at) }}</el-descriptions-item>
        </el-descriptions>
      </div>
    </el-card>

    <el-card class="password-card">
      <template #header>
        <div class="card-header">
          <span>🔐 修改密码</span>
        </div>
      </template>

      <el-form :model="passwordForm" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="旧密码" prop="old_password">
          <el-input v-model="passwordForm.old_password" type="password" show-password placeholder="请输入旧密码" />
        </el-form-item>
        <el-form-item label="新密码" prop="new_password">
          <el-input v-model="passwordForm.new_password" type="password" show-password placeholder="请输入新密码（至少6位）" />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirm_password">
          <el-input v-model="passwordForm.confirm_password" type="password" show-password placeholder="请再次输入新密码" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="changePassword" :loading="loading">修改密码</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="email-card">
      <template #header>
        <div class="card-header">
          <span>📧 修改邮箱</span>
        </div>
      </template>

      <el-form :model="emailForm" label-width="100px">
        <el-form-item label="邮箱">
          <el-input v-model="emailForm.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="updateEmail">保存</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { usersApi } from '../api'
import { useUserStore } from '../store/user'

const userStore = useUserStore()
const formRef = ref(null)
const loading = ref(false)

const passwordForm = reactive({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

const emailForm = reactive({
  email: ''
})

const validateConfirm = (rule, value, callback) => {
  if (value !== passwordForm.new_password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const rules = {
  old_password: [{ required: true, message: '请输入旧密码', trigger: 'blur' }],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码至少6个字符', trigger: 'blur' }
  ],
  confirm_password: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    { validator: validateConfirm, trigger: 'blur' }
  ]
}

const formatTime = (t) => t ? new Date(t).toLocaleString('zh-CN') : ''

const changePassword = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return

    loading.value = true
    const res = await usersApi.changePassword({
      old_password: passwordForm.old_password,
      new_password: passwordForm.new_password
    })
    loading.value = false

    if (res.code === 200) {
      ElMessage.success('密码修改成功')
      passwordForm.old_password = ''
      passwordForm.new_password = ''
      passwordForm.confirm_password = ''
    } else {
      ElMessage.error(res.message || '修改失败')
    }
  })
}

const updateEmail = async () => {
  const res = await usersApi.updateProfile({ email: emailForm.email })
  if (res.code === 200) {
    ElMessage.success('邮箱更新成功')
    userStore.fetchProfile()
  } else {
    ElMessage.error(res.message || '更新失败')
  }
}

onMounted(() => {
  emailForm.email = userStore.user?.email || ''
})
</script>

<style scoped>
.profile-page {
  max-width: 600px;
  margin: 0 auto;
}

.profile-card, .password-card, .email-card {
  margin-bottom: 24px;
}

.card-header {
  font-size: 16px;
  font-weight: 600;
}

.user-info {
  text-align: center;
}

.avatar-section {
  margin-bottom: 24px;
}

.avatar-section h2 {
  margin: 12px 0 8px 0;
}

.el-descriptions {
  margin-top: 16px;
}
</style>
