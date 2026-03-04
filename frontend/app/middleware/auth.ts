export default defineNuxtRouteMiddleware(async (to, from) => {
  const config = useRuntimeConfig()

  try {
    await $fetch(`${config.public.apiBase}/me`, {
      credentials: "include"
    })
  } catch (error: any) {
    if (error?.status === 401) {
      return navigateTo("/")
    }
  }
})