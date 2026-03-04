<script lang="ts" setup>
// definePageMeta({
//   middleware: "auth"
// })

const logout = () => {
  window.location.href = "http://localhost:5000/logout"
}

</script>

<template>
  <h2>User List Page</h2>
  <button @click="logout">Logout</button>
</template>
