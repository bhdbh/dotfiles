/* Compatibility fix for the Fedora Qt build recorded in keymap-fd.sha256. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdint.h>
#include <stdlib.h>
#include <unistd.h>

#define KEYMAP_HANDLER "_ZN15QtWaylandClient19QWaylandInputDevice8Keyboard15keyboard_keymapEjij"
#define KEYMAP_THUNK "_ZThn16_N15QtWaylandClient19QWaylandInputDevice8Keyboard15keyboard_keymapEjij"
typedef void (*keymap_handler)(void *, uint32_t, int32_t, uint32_t);

static void handle_keymap(const char *symbol, void *keyboard, uint32_t format,
                          int32_t fd, uint32_t size)
{
	keymap_handler original = (keymap_handler)dlvsym(RTLD_NEXT, symbol,
	                                                "Qt_6.11_PRIVATE_API");
	if (original == NULL)
		abort();

	original(keyboard, format, fd, size);
	/* wl_keyboard.keymap format 0 is NO_KEYMAP. This Qt build leaks its fd. */
	if (format == 0)
		close(fd);
}

void keyboard_keymap(void *, uint32_t, int32_t, uint32_t) __asm__(KEYMAP_HANDLER);
void keyboard_keymap_thunk(void *, uint32_t, int32_t, uint32_t) __asm__(KEYMAP_THUNK);

void keyboard_keymap(void *keyboard, uint32_t format, int32_t fd, uint32_t size)
{
	handle_keymap(KEYMAP_HANDLER, keyboard, format, fd, size);
}

void keyboard_keymap_thunk(void *keyboard, uint32_t format, int32_t fd, uint32_t size)
{
	handle_keymap(KEYMAP_THUNK, keyboard, format, fd, size);
}
