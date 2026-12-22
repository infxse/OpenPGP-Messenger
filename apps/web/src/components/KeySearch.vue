<script setup lang="ts">
import { ref } from 'vue';

// Placeholder island: will call the Django search API (roadmap step 7).
const query = ref('');
</script>

<template>
  <form @submit.prevent>
    <label for="key-search">Find a public key</label>
    <input id="key-search" v-model="query" type="search" placeholder="E-mail or fingerprint" />
    <p v-if="query">Searching for "{{ query }}" is not available yet.</p>
  </form>
</template>
