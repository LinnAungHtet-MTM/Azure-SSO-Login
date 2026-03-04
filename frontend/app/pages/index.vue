<script setup>
const login = () => {
  window.location.href = "http://localhost:5000/login"
}
</script>

<template>
  <div>
    <button @click="login">
      Login with Microsoft
    </button>
  </div>
</template>