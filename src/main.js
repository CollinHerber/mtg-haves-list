import { mount } from 'svelte'
import '@fontsource-variable/dm-sans'
import '@fontsource-variable/source-serif-4'
import 'mana-font/css/mana.min.css'
import 'keyrune/css/keyrune.min.css'
import './style.css'
import App from './App.svelte'

mount(App, { target: document.querySelector('#app') })
