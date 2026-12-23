import { defineConfig } from 'vite';

// Rutas relativas: el juego funciona igual en el dominio propio y en usuario.github.io/repositorio.
export default defineConfig({ base: './' });
