package com.surfswirl.bakery.ui.theme

import com.surfswirl.bakery.ui.theme.night
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Typography
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp
import com.surfswirl.bakery.R
import com.surfswirl.bakery.game.Theme

val Fredoka = FontFamily(Font(R.font.fredoka_semibold, FontWeight.SemiBold), Font(R.font.fredoka_bold, FontWeight.Bold))
val Nunito = FontFamily(Font(R.font.nunito_semibold, FontWeight.Normal), Font(R.font.nunito_semibold, FontWeight.SemiBold),
    Font(R.font.nunito_extrabold, FontWeight.Bold), Font(R.font.nunito_extrabold, FontWeight.ExtraBold))

object Palette {
    /** Dark mode (Settings → Dark mode). Set by [BakeryTheme]; the whole UI is rebuilt when it changes. */
    var dark = false
    /** Text and outlines. In dark mode text turns light; [Ink] always stays dark brown (outlines, shadows). */
    val Cocoa get() = if (dark) Color(0xFFF6EADF) else Ink
    val CocoaSoft get() = if (dark) Color(0xFFCDB6A6) else Color(0xFF8A5A44)
    val Ink = Color(0xFF5B3220)
    /** Panels and cards. */
    val Cream get() = if (dark) Color(0xFF2E2634) else Color(0xFFFFF8EE)
    /** White tiles and circles. */
    val Card get() = if (dark) Color(0xFF3A3042) else Color.White
    /** Borders that are white in light mode. */
    val Edge get() = if (dark) Color(0xFF524560) else Color.White
    val Coin = Color(0xFFFFC21A)
    val Ruby = Color(0xFFFF3D7F)
    val RubyDark = Color(0xFFD12A63)
    val Energy = Color(0xFF3CCB5A)
    val Green = Color(0xFF34C759)
    val GreenDark = Color(0xFF1E9E43)
    val Pink = Color(0xFFFF6FA8)
    val PinkDark = Color(0xFFD94A86)
    val Orange = Color(0xFFFF9F2E)
    val OrangeDark = Color(0xFFE07A10)
    val Blue = Color(0xFF3FA9F5)
    val BlueDark = Color(0xFF1E7FCC)
    val Purple = Color(0xFFA86BFF)
    val PurpleDark = Color(0xFF7D45D9)
    val Gold = Color(0xFFFFCF3F)
    val GoldDark = Color(0xFFE0A800)
    val Gray = Color(0xFFB9AFA8)
    val GrayDark = Color(0xFF8F8580)
}

data class GameColors(
    val bgTop: Color, val bgBottom: Color, val accent: Color, val tileA: Color, val tileB: Color, val frame: Color,
    val theme: Theme,
)

val LocalGameColors = staticCompositionLocalOf<GameColors> { error("no theme") }

/** The baker's chosen look, for scenes and portraits. */
val LocalAvatar = androidx.compose.runtime.compositionLocalOf { com.surfswirl.bakery.game.Avatar() }

fun Theme.colors(): GameColors {
    val base = GameColors(Color(bgTop), Color(bgBottom), Color(accent), Color(tileA), Color(tileB), Color(boardFrame), this)
    if (!Palette.dark) return base
    // Dark mode keeps each season's hue, just at night.
    fun d(c: Color, f: Float) = androidx.compose.ui.graphics.lerp(c, Color(0xFF1C1724), f)
    return base.copy(bgTop = d(base.bgTop, 0.82f), bgBottom = d(base.bgBottom, 0.86f), tileA = d(base.tileA, 0.78f), tileB = d(base.tileB, 0.72f), frame = d(base.frame, 0.45f))
}

/** In dark mode, light colours (backgrounds) turn into dark ones that keep a hint of their colour. */
fun Color.night(): Color = if (!Palette.dark || luminance() < 0.6f) this else androidx.compose.ui.graphics.lerp(this, Color(0xFF2A2230), 0.80f)

@Composable
fun BakeryTheme(theme: Theme, dark: Boolean = false, content: @Composable () -> Unit) {
    Palette.dark = dark
    val c = theme.colors()
    val type = Typography(
        displaySmall = TextStyle(fontFamily = Fredoka, fontWeight = FontWeight.Bold, fontSize = 30.sp, color = Palette.Cocoa),
        headlineSmall = TextStyle(fontFamily = Fredoka, fontWeight = FontWeight.Bold, fontSize = 24.sp, color = Palette.Cocoa),
        titleLarge = TextStyle(fontFamily = Fredoka, fontWeight = FontWeight.Bold, fontSize = 21.sp, color = Palette.Cocoa),
        titleMedium = TextStyle(fontFamily = Fredoka, fontWeight = FontWeight.SemiBold, fontSize = 17.sp, color = Palette.Cocoa),
        titleSmall = TextStyle(fontFamily = Fredoka, fontWeight = FontWeight.SemiBold, fontSize = 14.sp, color = Palette.Cocoa),
        bodyLarge = TextStyle(fontFamily = Nunito, fontWeight = FontWeight.SemiBold, fontSize = 16.sp, color = Palette.Cocoa),
        bodyMedium = TextStyle(fontFamily = Nunito, fontWeight = FontWeight.SemiBold, fontSize = 14.sp, color = Palette.Cocoa),
        bodySmall = TextStyle(fontFamily = Nunito, fontWeight = FontWeight.SemiBold, fontSize = 12.sp, color = Palette.CocoaSoft),
        labelLarge = TextStyle(fontFamily = Fredoka, fontWeight = FontWeight.SemiBold, fontSize = 16.sp),
        labelMedium = TextStyle(fontFamily = Fredoka, fontWeight = FontWeight.SemiBold, fontSize = 13.sp),
        labelSmall = TextStyle(fontFamily = Fredoka, fontWeight = FontWeight.SemiBold, fontSize = 11.sp),
    )
    val scheme = lightColorScheme(primary = c.accent, secondary = Palette.Pink, background = c.bgTop, surface = Palette.Cream,
        onSurface = Palette.Cocoa, onBackground = Palette.Cocoa)
    androidx.compose.runtime.CompositionLocalProvider(LocalGameColors provides c) {
        // key(dark): rebuild everything when the mode changes, so every colour is read again
        androidx.compose.runtime.key(dark) {
            MaterialTheme(colorScheme = scheme, typography = type) {
                // text without its own colour follows the mode too
                androidx.compose.runtime.CompositionLocalProvider(androidx.compose.material3.LocalContentColor provides Palette.Cocoa, content = content)
            }
        }
    }
}
