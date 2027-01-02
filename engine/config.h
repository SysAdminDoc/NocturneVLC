/* config.h for building the Nocturne engine (a skins2 fork) out of VLC's tree,
 * matching VideoLAN's VLC 3.0.x Windows builds: mingw-w64, large file offsets, msvcrt on x64 and the UCRT
 * on ARM64 (the toolchain picks the runtime; nothing here depends on which). */
#ifndef NOCTURNE_ENGINE_CONFIG_H
#define NOCTURNE_ENGINE_CONFIG_H

/* struct stat must match libvlccore's _stati64 (vlc_stat) */
#define _FILE_OFFSET_BITS 64
#define __USE_MINGW_ANSI_STDIO 1
#ifndef UNICODE
# define UNICODE
#endif
#ifndef _UNICODE
# define _UNICODE
#endif
#ifndef _WIN32_WINNT
# define _WIN32_WINNT 0x0601
#endif
#ifndef WINVER
# define WINVER 0x0601
#endif
#ifndef _WIN32_IE
# define _WIN32_IE 0x0600
#endif

#define PACKAGE "vlc"
#define PACKAGE_NAME "vlc"
#define PACKAGE_VERSION "3.0.24"
#define VERSION "3.0.24"
#define COPYRIGHT_YEARS "1996-2026"
/* the engine is VideoLAN's skins2 code plus Nocturne's changes; in-tree builds get this from __LIBVLC__ */
#define VLC_MODULE_COPYRIGHT VLC_COPYRIGHT_VIDEOLAN

#define WIN32_SKINS 1
#define HAVE_FRIBIDI 1
#define FRIBIDI_LIB_STATIC 1
#define HAVE_LRINT 1
#define HAVE_LRINTF 1

/* functions the mingw-w64 runtime provides, so vlc_fixups.h leaves them alone */
#define HAVE_ATOF 1
#define HAVE_ATOLL 1
#define HAVE_GETENV 1
#define HAVE_GETPID 1
#define HAVE_GETTIMEOFDAY 1
#define HAVE_LLDIV 1
#define HAVE_NANF 1
#define HAVE_REWIND 1
#define HAVE_STRCASECMP 1
#define HAVE_STRDUP 1
#define HAVE_STRNLEN 1
#define HAVE_STRTOF 1
#define HAVE_STRTOK_R 1
#define HAVE_STRTOLL 1
#define HAVE_SWAB 1
#define HAVE_STRUCT_TIMESPEC 1
#define HAVE_MAX_ALIGN_T 1
#define HAVE_SEARCH_H 1

#if defined(__cplusplus) && !defined(restrict)
# define restrict __restrict__
#endif

#include <vlc_fixups.h>

#endif
