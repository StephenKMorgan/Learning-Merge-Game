package com.surfswirl.bakery.ui.screens

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyListScope
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.surfswirl.bakery.game.GameState
import com.surfswirl.bakery.game.Keepsakes
import com.surfswirl.bakery.game.Story
import com.surfswirl.bakery.game.TripDef
import com.surfswirl.bakery.game.Trips
import com.surfswirl.bakery.ui.Dialog
import com.surfswirl.bakery.ui.GameViewModel
import com.surfswirl.bakery.ui.Screen
import com.surfswirl.bakery.ui.Ui
import com.surfswirl.bakery.ui.components.Badge
import com.surfswirl.bakery.ui.components.CandyButton
import com.surfswirl.bakery.ui.components.ItemArt
import com.surfswirl.bakery.ui.components.OutlinedText
import com.surfswirl.bakery.ui.components.Panel
import com.surfswirl.bakery.ui.components.ProgressBar
import com.surfswirl.bakery.ui.components.bob
import com.surfswirl.bakery.ui.components.pulse
import com.surfswirl.bakery.ui.theme.Palette
import com.surfswirl.bakery.ui.theme.night

// ------------------------------------------------------------------ trip progress helpers

fun tripPlaceOpen(t: TripDef, p: Story.Place, s: GameState) = p.chapter <= Trips.chapterIndex(t, s.tasksDone)

fun tripPlaceHasNews(t: TripDef, p: Story.Place, s: GameState): Boolean {
    if (p.chapter != Trips.chapterIndex(t, s.tasksDone)) return false
    val next = Trips.nextTask(t, s.tasksDone) ?: return false
    return Trips.cheer(s, t.id) >= next.cost
}

// ------------------------------------------------------------------ the trip's map

/** A trip's own little map: a pin per place (in story order) and the dock to fly home. */
@Composable
fun TripMapScreen(vm: GameViewModel, state: GameState, t: TripDef) {
    val ctx = LocalContext.current
    val map = remember(t.map) { MapData.get(ctx, t.map) }
    val img = remember(t.map) { Scenes.image(ctx, "${t.map}.webp") }
    val current = t.places.getOrNull(Trips.chapterIndex(t, state.tasksDone))?.id
    Column(Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding()) {
        ScreenHeader(vm, state, t.mapTitle)
        TripCheerBar(state, t)
        if (map == null || img == null) return
        BoxWithConstraints(Modifier.fillMaxSize()) {
            val k = constraints.maxWidth / map.w.toFloat()
            val density = LocalDensity.current
            Box(Modifier.fillMaxSize().background(Color(0xFFDCEBF5).night()).verticalScroll(rememberScrollState())) {
                Box(Modifier.fillMaxWidth().aspectRatio(map.w / map.h.toFloat()).clipToBounds()) {
                    androidx.compose.foundation.Image(img, contentDescription = "Map of ${t.name}", modifier = Modifier.fillMaxWidth().aspectRatio(map.w / map.h.toFloat()))
                    MapLife(map.anims, k, Modifier.matchParentSize())
                    MapSnow(Modifier.matchParentSize())
                    for (p in t.places) {
                        val spot = map.spots[p.id] ?: continue
                        val cx = with(density) { (spot[0] * k).toDp() }
                        val cy = with(density) { (spot[1] * k).toDp() }
                        if (tripPlaceOpen(t, p, state)) MapPin(p.name, p.icon, cx, cy, tripPlaceHasNews(t, p, state), p.id == current) { vm.openPlace(p.id) }
                        else LockedLabel("${p.name} · after ${t.places.getOrNull(p.chapter - 1)?.name ?: ""}", cx, cy) {
                            vm.toast("Finish ${t.chapters.getOrNull(p.chapter - 1)?.title ?: "the last place"} first!")
                        }
                    }
                    map.spots["${t.id}_shop"]?.takeIf { t.shop.isNotEmpty() }?.let { spot ->
                        val cx = with(density) { (spot[0] * k).toDp() }
                        val cy = with(density) { (spot[1] * k).toDp() }
                        if (Trips.shopOpen(t, state)) MapPin(t.shopName, t.shopArt, cx, cy, "trip_shop_${t.id}" !in state.seenStory, false) { vm.openTripShop(t.id) }
                        else LockedLabel("${t.shopName} · after ${t.places.lastOrNull()?.name ?: ""}", cx, cy) {
                            vm.toast("The elves open their shop once every job on the island is done!")
                        }
                    }
                    map.spots["dock"]?.let { spot ->
                        val cx = with(density) { (spot[0] * k).toDp() }
                        val cy = with(density) { (spot[1] * k).toDp() }
                        MapPin("Fly home", t.vehicleArt, cx, cy, false, false) { vm.fly("") }
                    }
                }
            }
        }
    }
}

@Composable
fun TripCheerBar(state: GameState, t: TripDef) {
    val done = t.chapters.sumOf { c -> c.tasks.count { it.id in state.tasksDone } }
    val total = t.chapters.sumOf { it.tasks.size }
    Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp), verticalAlignment = Alignment.CenterVertically) {
        Text("Jobs done ", style = MaterialTheme.typography.titleSmall)
        ProgressBar(done / total.toFloat(), Modifier.weight(1f), Palette.Ruby, 14.dp, "$done / $total")
    }
}

/** Gentle snow over a trip map. */
@Composable
fun MapSnow(modifier: Modifier) {
    val time = mapClock()
    androidx.compose.foundation.Canvas(modifier) {
        val r = kotlin.random.Random(11)
        repeat(70) {
            val x0 = r.nextFloat(); val speed = 0.02f + r.nextFloat() * 0.03f; val phase = r.nextFloat()
            val y = ((phase + time * speed) % 1f) * size.height
            val x = (x0 * size.width + kotlin.math.sin(time * 0.8f + it) * 14f)
            drawCircle(Color.White.copy(alpha = 0.75f), radius = 2f + (it % 3) * 1.4f, center = androidx.compose.ui.geometry.Offset(x, y))
        }
    }
}

@Composable
private fun LockedLabel(text: String, cx: androidx.compose.ui.unit.Dp, cy: androidx.compose.ui.unit.Dp, onClick: () -> Unit) {
    Row(Modifier.offset(cx - 80.dp, cy - 18.dp).width(160.dp).semantics { contentDescription = "Locked $text" }
        .clickable(onClick = onClick).clip(RoundedCornerShape(50)).background(Color(0xCCFFFFFF))
        .border(1.5.dp, Color(0x66A0AEC0), RoundedCornerShape(50)).padding(horizontal = 8.dp, vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.Center) {
        ItemArt("locked", Modifier.size(16.dp)); Spacer(Modifier.width(4.dp))
        Text(text, style = MaterialTheme.typography.labelSmall, textAlign = TextAlign.Center, color = Color(0xFF6B5A50), maxLines = 2)
    }
}

// ------------------------------------------------------------------ a trip place

fun LazyListScope.tripPlace(vm: GameViewModel, state: GameState, t: TripDef, place: Story.Place, done: Set<String>) {
    val chapter = t.chapters[place.chapter]
    val count = chapter.tasks.count { it.id in state.tasksDone }
    val current = place.chapter == Trips.chapterIndex(t, state.tasksDone)
    val next = if (current) Trips.nextTask(t, state.tasksDone) else null
    val cheer = Trips.cheer(state, t.id)
    val open = Trips.isOpen(t, state, vm.today())
    item {
        Panel(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(10.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(chapter.title, Modifier.weight(1f), style = MaterialTheme.typography.titleLarge)
                    Badge(t.name, color = Palette.RubyDark)
                }
                Spacer(Modifier.height(4.dp))
                ProgressBar(count.toFloat() / chapter.tasks.size, Modifier.fillMaxWidth(), Palette.Ruby, 18.dp, "$count / ${chapter.tasks.size} tasks")
                Spacer(Modifier.height(8.dp))
                SceneView(place.scene, done, next?.id, onTapLayer = { vm.sceneTap(it) }, onExpand = { vm.pushDialog(Dialog.Visit(place.scene)) })
                Text("Tap anything in the picture to relive its story · ⤢ to explore", style = MaterialTheme.typography.bodySmall,
                    modifier = Modifier.fillMaxWidth().padding(top = 4.dp), textAlign = TextAlign.Center)
            }
        }
    }
    item {
        when {
            next != null && open -> Panel(Modifier.fillMaxWidth(), color = Color(0xFFFFEEF0).night()) {
                Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
                    ItemArt(next.art, Modifier.size(64.dp).bob(3f))
                    Spacer(Modifier.width(10.dp))
                    Column(Modifier.weight(1f)) {
                        Text("Next task", style = MaterialTheme.typography.bodySmall)
                        Text(next.title, style = MaterialTheme.typography.titleMedium)
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            ItemArt(t.currencyArt, Modifier.size(20.dp)); Text(" ${next.cost} ${t.currency}", style = MaterialTheme.typography.titleSmall)
                        }
                    }
                    val can = cheer >= next.cost
                    CandyButton(if (can) "Do it!" else "Need ${next.cost - cheer}", Modifier.width(132.dp).pulse(can),
                        enabled = can, color = Palette.Ruby, dark = Palette.RubyDark) { vm.doTask(next.id) }
                }
            }
            count == chapter.tasks.size -> Panel(Modifier.fillMaxWidth()) {
                Text(if (place.chapter == t.chapters.size - 1) "Merry Christmas! You saved Christmas at the North Pole." else "All done here! The next place is open on the map.",
                    Modifier.padding(16.dp).fillMaxWidth(), style = MaterialTheme.typography.bodyLarge, textAlign = TextAlign.Center)
            }
            else -> {}
        }
    }
    if (next != null && open) item {
        Text("Fill orders on the ${t.name.removePrefix("The ")} board for ${t.currency}.", style = MaterialTheme.typography.bodySmall,
            modifier = Modifier.fillMaxWidth(), textAlign = TextAlign.Center)
    }
    val finished = chapter.tasks.filter { it.id in state.tasksDone }.reversed()
    if (finished.isNotEmpty()) item { Text("Finished here (tap to replay the story)", style = MaterialTheme.typography.titleSmall) }
    items(finished, key = { it.id }) { task ->
        Panel(Modifier.fillMaxWidth().clickable { vm.pushDialog(Dialog.Talk(task.after, task.title)) }) {
            Row(Modifier.padding(8.dp), verticalAlignment = Alignment.CenterVertically) {
                ItemArt(task.art, Modifier.size(36.dp)); Spacer(Modifier.width(8.dp))
                Text(task.title, Modifier.weight(1f), style = MaterialTheme.typography.bodyLarge)
                Text("✓", color = Palette.Green, style = MaterialTheme.typography.titleLarge)
            }
        }
    }
}

// ------------------------------------------------------------------ harbour: tickets and flights

/** On a location's card (the harbour): the trip that leaves from here. */
@Composable
fun TripDeparture(vm: GameViewModel, state: GameState, t: TripDef) {
    val today = vm.today()
    val st = Trips.state(state, t.id)
    Panel(Modifier.fillMaxWidth().padding(vertical = 4.dp), color = Color(0xFFEAF5FF).night()) {
        Column(Modifier.padding(12.dp), horizontalAlignment = Alignment.CenterHorizontally) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                ItemArt(t.vehicleArt, Modifier.size(56.dp).bob(3f)); Spacer(Modifier.width(8.dp))
                Column(Modifier.weight(1f)) {
                    Text("${t.vehicle} to ${t.name}", style = MaterialTheme.typography.titleMedium)
                    Text(t.blurb, style = MaterialTheme.typography.bodySmall)
                }
            }
            Spacer(Modifier.height(8.dp))
            when {
                st.closed || today.isAfter(t.closes) -> Text("${t.name} is closed until next year. Thanks for visiting!", style = MaterialTheme.typography.bodyMedium, textAlign = TextAlign.Center)
                !Trips.isOpen(t, state, today) -> Text(t.earlyHint, style = MaterialTheme.typography.bodyMedium, textAlign = TextAlign.Center)
                !st.ticket -> {
                    Text("A ticket costs ${t.ticketPuzzles} brain puzzles. It's good for as many flights as you like until ${monthDay(t.closes)}.",
                        style = MaterialTheme.typography.bodySmall, textAlign = TextAlign.Center)
                    Spacer(Modifier.height(6.dp))
                    CandyButton("Get a ticket", Modifier.fillMaxWidth().pulse(), icon = "ticket", color = Palette.Blue, dark = Palette.BlueDark) { vm.buyTicket(t.id) }
                }
                state.at == t.id -> CandyButton("Fly home", Modifier.fillMaxWidth(), icon = t.vehicleArt, color = Palette.Blue, dark = Palette.BlueDark) { vm.fly("") }
                else -> CandyButton("Fly to ${t.name}", Modifier.fillMaxWidth().pulse(), icon = t.vehicleArt, color = Palette.Blue, dark = Palette.BlueDark) { vm.fly(t.id) }
            }
        }
    }
}

private fun monthDay(d: java.time.LocalDate) = "${d.month.name.lowercase().replaceFirstChar { it.uppercase() }} ${d.dayOfMonth}"

/** The plane crossing the sky between boards. */
@Composable
fun FlightOverlay(vm: GameViewModel, ui: Ui) {
    val to = ui.flight ?: return
    val t = Trips.byId(to)
    val progress = remember(ui.flightId) { Animatable(0f) }
    LaunchedEffect(ui.flightId) {
        progress.animateTo(1f, tween(2600, easing = LinearEasing))
        vm.flightDone()
    }
    val p = progress.value
    val north = to.isNotEmpty()
    Box(Modifier.fillMaxSize().background(Brush.verticalGradient(
        if (north) listOf(Color(0xFF8FC8F0), Color(0xFFDDEFFF), Color(0xFFFFFFFF)) else listOf(Color(0xFF9ED6F5), Color(0xFFFFE8C8))))
        .clickable(remember { androidx.compose.foundation.interaction.MutableInteractionSource() }, null) {}
        .semantics { contentDescription = "Flying" }) {
        BoxWithConstraints(Modifier.fillMaxSize()) {
            val w = maxWidth; val h = maxHeight
            // Clouds drift past
            for (i in 0 until 6) {
                val y = h * (0.12f + i * 0.14f)
                val x = w * (((1.2f - (p * (0.8f + i * 0.15f) + i * 0.23f)) % 1.4f) - 0.2f)
                Box(Modifier.offset(x, y).size(width = 120.dp + 30.dp * (i % 3), height = 44.dp).clip(RoundedCornerShape(50)).background(Color.White.copy(alpha = 0.85f)))
            }
            if (north) MapSnow(Modifier.fillMaxSize())
            val px = w * (-0.25f + p * 1.3f)
            val py = h * 0.42f + (kotlin.math.sin(p * 9f) * 10f).dp
            // Surf rides in the open cockpit: drawn first, so the plane's body hides the bottom of his head
            val plane = 140.dp
            Box(Modifier.offset(px, py).size(plane).graphicsLayer { rotationZ = kotlin.math.sin(p * 9f) * 4f }) {
                ItemArt("surf_face", Modifier.offset(plane * 0.5f - plane * 0.14f, plane * 0.35f - plane * 0.14f).size(plane * 0.28f)
                    .graphicsLayer { rotationZ = kotlin.math.sin(p * 23f) * 6f })
                ItemArt(t?.vehicleArt ?: Trips.byId(vm.state.value.parked.keys.firstOrNull { it != Trips.HOME } ?: "")?.vehicleArt ?: "seaplane",
                    Modifier.fillMaxSize())
            }
            Column(Modifier.fillMaxWidth().padding(top = h * 0.7f), horizontalAlignment = Alignment.CenterHorizontally) {
                OutlinedText(if (north) "Flying to ${t?.name ?: "somewhere new"}…" else "Flying home to Maple Lane…", 24, outline = Palette.BlueDark)
            }
        }
    }
}

// ------------------------------------------------------------------ naming and keepsakes

@Composable
fun NameDialog(vm: GameViewModel, d: Dialog.NameIt) {
    var name by remember(d) { mutableStateOf(d.suggestion) }
    Card(vm, "Name them!", closable = false) {
        ItemArt("deer", Modifier.size(110.dp).bob())
        Text(d.prompt, style = MaterialTheme.typography.bodyLarge, textAlign = TextAlign.Center)
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(value = name, onValueChange = { name = it.take(com.surfswirl.bakery.game.Looks.MAX_NAME) },
            label = { Text("Name") }, singleLine = true, shape = RoundedCornerShape(16.dp),
            keyboardOptions = androidx.compose.foundation.text.KeyboardOptions(capitalization = androidx.compose.ui.text.input.KeyboardCapitalization.Words),
            modifier = Modifier.fillMaxWidth().semantics { contentDescription = "Reindeer name" })
        Spacer(Modifier.height(10.dp))
        CandyButton("That's their name!", Modifier.fillMaxWidth()) { vm.setName(d.key, name) }
    }
}

/** A trip's shop: trade the trip's currency for coins, gems, energy and gifts once every job is done. */
@Composable
fun TripShop(vm: GameViewModel, state: GameState, tripId: String) {
    val t = Trips.byId(tripId) ?: return
    val cheer = Trips.cheer(state, t.id)
    Card(vm, t.shopName) {
        ItemArt(t.shopArt, Modifier.size(72.dp).bob(3f))
        Row(verticalAlignment = Alignment.CenterVertically) {
            ItemArt(t.currencyArt, Modifier.size(26.dp)); Text(" $cheer ${t.currency} to spend", style = MaterialTheme.typography.titleSmall)
        }
        Spacer(Modifier.height(8.dp))
        for (row in t.shop.chunked(2)) {
            Row(Modifier.fillMaxWidth().padding(vertical = 4.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                for (o in row) {
                    val can = cheer >= o.cost
                    Panel(Modifier.weight(1f).semantics { contentDescription = "Buy ${o.name}" }.clickable { vm.buyWithCheer(t.id, o.id) },
                        color = Color(0xFFFFF3E0).night()) {
                        Column(Modifier.fillMaxWidth().padding(8.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                            ItemArt(o.art, Modifier.size(52.dp).then(if (can) Modifier.bob(2f) else Modifier))
                            Text(o.name, style = MaterialTheme.typography.labelLarge, textAlign = TextAlign.Center, maxLines = 2)
                            Spacer(Modifier.height(4.dp))
                            Row(Modifier.clip(RoundedCornerShape(50)).background(if (can) Palette.Green else Color(0xFFB8AFA6)).padding(horizontal = 10.dp, vertical = 3.dp),
                                verticalAlignment = Alignment.CenterVertically) {
                                ItemArt(t.currencyArt, Modifier.size(18.dp)); OutlinedText(" ${o.cost}", 15, outline = if (can) Palette.GreenDark else Color(0xFF7A716A))
                            }
                        }
                    }
                }
                if (row.size == 1) Spacer(Modifier.weight(1f))
            }
        }
        Spacer(Modifier.height(6.dp))
        Text("Leftover ${t.currency} turns into coins when ${t.name.removePrefix("The ").let { "the $it" }} closes.", style = MaterialTheme.typography.bodySmall,
            textAlign = TextAlign.Center, color = Palette.CocoaSoft)
    }
}

/** The glass case in the bakery: every keepsake cookie earned, and the ones still to find. */
@Composable
fun KeepsakeCase(vm: GameViewModel, state: GameState) {
    Card(vm, "Keepsake Case") {
        Text("A cookie for every event you finish. They never go stale.", style = MaterialTheme.typography.bodyMedium, textAlign = TextAlign.Center)
        Spacer(Modifier.height(10.dp))
        val earned = state.keepsakes.mapNotNull { id -> Keepsakes.parse(id)?.let { (k, y) -> Keepsakes.def(k)?.let { it to y } } }
            .sortedWith(compareBy({ it.second }, { Keepsakes.kinds.indexOf(it.first) }))
        val missing = Keepsakes.kinds.filter { k -> earned.none { it.first.kind == k.kind } }
        val cells: List<Pair<Keepsakes.Def, Int?>> = earned.map { it.first to it.second } + missing.map { it to null }
        Box(Modifier.fillMaxWidth().clip(RoundedCornerShape(18.dp))
            .background(Brush.verticalGradient(listOf(Color(0xFFE9F6FF), Color(0xFFD3E8F5))))
            .border(4.dp, Color(0xFFB07A45), RoundedCornerShape(18.dp)).padding(8.dp)) {
            Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                for (row in cells.chunked(3)) {
                    Column {
                        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceEvenly) {
                            for ((def, year) in row) Column(Modifier.width(92.dp).semantics { contentDescription = if (year != null) "Keepsake ${def.name} $year" else "Missing keepsake ${def.name}" }
                                .clickable { vm.toast(if (year != null) "${def.name} $year" else def.how) },
                                horizontalAlignment = Alignment.CenterHorizontally) {
                                ItemArt(def.art, Modifier.size(64.dp).then(if (year != null) Modifier.bob(2f) else Modifier), silhouette = year == null, alpha = if (year == null) 0.35f else 1f)
                                Text(if (year != null) "${def.name}\n$year" else "?", style = MaterialTheme.typography.labelSmall,
                                    textAlign = TextAlign.Center, color = Color(0xFF5B3220), maxLines = 2)
                            }
                        }
                        // the shelf
                        Box(Modifier.fillMaxWidth().height(8.dp).clip(RoundedCornerShape(4.dp)).background(Color(0xFFC89060)))
                    }
                }
            }
        }
        Spacer(Modifier.height(8.dp))
        Text("${earned.size} collected", style = MaterialTheme.typography.titleSmall)
    }
}
