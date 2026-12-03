package com.surfswirl.bakery.game

import java.time.LocalDate
import kotlin.random.Random

/**
 * Trips: a second board somewhere else (the North Pole), reached from a Maple Lane location (the harbour).
 *
 * How boards work: the board on screen always lives in GameState.board / orders, so every board rule in Engine
 * works unchanged. The other boards wait in GameState.parked ("home" = the bakery while you're away). Flying
 * swaps them. Each trip has its own generators and chains (ChainDef.trip / GeneratorDef.trip), customers,
 * a currency earned from its orders (cheer) and chapters with places on its own little map.
 *
 * To add a trip: add its chains and generators in Content (with trip = id), its characters (trip = id), a
 * TripDef here, its scenes (tools/scenes) and its map (tools/scenes/<map>.py). Ids are stored in the save.
 */
data class TripDef(
    val id: String,
    val name: String,
    /** The Maple Lane location you leave from. */
    val from: String,
    val vehicle: String,
    val vehicleArt: String,
    val blurb: String,
    /** Opens for everyone on this day... */
    val opens: LocalDate,
    /** ...or earlier, once this is true. */
    val openEarly: (GameState) -> Boolean,
    val earlyHint: String,
    /** Last day (inclusive). After it the trip's board is packed away for good (items become coins). */
    val closes: LocalDate,
    /** The ticket is paid with puzzles, like the shop. */
    val ticketEffort: Double,
    val ticketPuzzles: Int,
    val theme: String,
    val currency: String,
    val currencyArt: String,
    val generators: List<String>,
    /** Cells (row, col) for each generator, in order. */
    val genCells: List<Pair<Int, Int>>,
    /** What hides under the opening obstacles. */
    val coverPool: List<String>,
    val cover: String,
    val customers: List<String>,
    val orderLines: List<String>,
    /** Item levels orders ask for, per chapter. */
    val orderLevels: List<IntRange>,
    val chapters: List<Chapter>,
    val places: List<Story.Place>,
    /** The trip's map (assets/scenes/<map>.json and .webp). */
    val map: String,
    val mapTitle: String,
    val opening: List<Line>,
    val firstArrival: List<Line>,
    val arrival: List<Line>,
    val departure: List<Line>,
    /** Asked for when you first arrive: a name the player picks (key in GameState.names). */
    val nameKey: String? = null,
    val namePrompt: String = "",
    val nameDefault: String = "",
    /** The keepsake cookie for finishing every chapter. */
    val keepsake: String,
    /** A shop that opens once every chapter is done: trade the trip's currency for coins, gems and treats (map spot "<id>_shop"). */
    val shop: List<CheerOffer> = emptyList(),
    val shopName: String = "",
    val shopArt: String = "",
    val shopLines: List<Line> = emptyList(),
    /** Coins per point of the currency left over when the trip closes. */
    val leftoverCoins: Int = 3,
)

data class CheerOffer(val id: String, val name: String, val art: String, val reward: Reward, val cost: Int)

object Trips {
    const val HOME = "home"

    val northPole: TripDef = TripDef(
        id = "northpole", name = "The North Pole", from = "harbor", vehicle = "Seaplane", vehicleArt = "seaplane",
        blurb = "Santa's workshop is behind on everything. Walt's seaplane can get you there.",
        opens = LocalDate.of(2026, 12, 15),
        openEarly = { s -> Events.byId("frosty")!!.let { ev -> s.eventId == ev.id && ev.milestones.indices.all { it in s.eventClaimed } } },
        earlyHint = "Opens December 15, or as soon as you've decorated the whole cottage",
        closes = LocalDate.of(2027, 1, 6),
        ticketEffort = 3.0, ticketPuzzles = 2,
        theme = "northpole", currency = "Holiday Cheer", currencyArt = "christmas_tree",
        generators = listOf("np_workshop", "np_oven", "np_barn"),
        genCells = listOf(4 to 1, 4 to 3, 4 to 5),
        coverPool = listOf("toyshop:1", "toyshop:2", "toyshop:3", "peppermint:1", "peppermint:2", "peppermint:3",
            "reindeer:1", "reindeer:2", "reindeer:3", "coins:2", "energy:1", "energy:2", "rubies:1", "chest:1"),
        cover = "drift",
        customers = listOf("pip", "tinsel", "mrs_claus", "reindeer", "hoot", "bjorn", "santa"),
        orderLines = listOf(
            "One %s, please! The toy list is twelve miles long this year.",
            "Could I get a %s? Elves run on cookies and good cheer.",
            "%s, please! And maybe a scratch behind the ears for Surf.",
            "A %s for the big night! Is it Christmas Eve yet? Is it now?",
            "Do you have a %s? Mrs. Claus says you're the best baker south of here.",
            "I'd love a %s. It's so cozy since you arrived!",
        ),
        orderLevels = listOf(2..4, 2..5, 3..5, 3..6),
        chapters = listOf(
            Chapter("np1", "The Elf Workshop", "np_workshop", listOf(
                Line("pip", "You must be Mandy! Pip, head of toys. Well, assistant head. Well, I'm in charge of the glue."),
                Line("tinsel", "And I'm Tinsel! The workshop has been a mess since the big snowstorm. Can you help us get it humming?"),
                Line("mandy", "Of course! Fill the orders, earn some Holiday Cheer, and we'll fix it up one thing at a time."),
            ), listOf(
                Task("np_lamps", "Light the workshop lamps", "light_bulb", 20, 0.5f, 0.12f, 0.2f, listOf(
                    Line("tinsel", "Light! I can see my workbench again. And… three lost reindeer bells."),
                    Line("surf", "*finds a fourth one under the bench*"))),
                Task("np_bench", "Fix the toy bench", "hammer_and_wrench", 35, 0.3f, 0.7f, 0.25f, listOf(
                    Line("pip", "Tap, tap, tap… good as new! Better than new. Christmas new."),
                    Line("mandy", "It even smells like pine shavings and cinnamon. Somehow."))),
                Task("np_shelves", "Fill the toy shelves", "teddy_bear", 50, 0.15f, 0.45f, 0.2f, listOf(
                    Line("tinsel", "Teddy bears on top, toy drums in the middle, kites at the bottom so they can't fly off."),
                    Line("surf", "*very politely does not chew a single teddy bear*"))),
                Task("np_train", "Set the toy train running", "locomotive", 70, 0.65f, 0.82f, 0.25f, listOf(
                    Line("pip", "Choo choo! It carries finished toys straight to the wrapping station."),
                    Line("surf", "*chases it around the track three times, then lies down very satisfied*"))),
                Task("np_wrap", "Open the wrapping station", "wrapped_gift", 90, 0.82f, 0.58f, 0.22f, listOf(
                    Line("tinsel", "Paper, ribbons, bows… we're back in business! Mrs. Claus wants to meet you, Mandy."),
                    Line("mandy", "I'd love that. Something tells me she bakes."))),
            ), Reward(coins = 150, rubies = 10, items = listOf("chest:1"))),
            Chapter("np2", "Mrs. Claus's Kitchen", "np_kitchen", listOf(
                Line("mrs_claus", "A fellow baker! Oh, how wonderful. My kitchen has been cold since the snowstorm, dear."),
                Line("mrs_claus", "Santa can't fly without his peppermint cookies. It's tradition. Will you help me bake?"),
                Line("mandy", "Peppermint cookies? I've never made those. Let's invent the best ones ever."),
            ), listOf(
                Task("np_oven", "Fire up the big oven", "fire", 60, 0.2f, 0.6f, 0.25f, listOf(
                    Line("mrs_claus", "Listen to it crackle! This old oven has baked cookies for three hundred Christmases."),
                    Line("surf", "*lies down right in front of it*"))),
                Task("np_mint", "Roll the peppermint dough", "candy_cane", 80, 0.5f, 0.72f, 0.2f, listOf(
                    Line("mandy", "Red swirl, white swirl, a pinch of cinnamon… for luck."),
                    Line("mrs_claus", "Cinnamon in a peppermint cookie? Dear, that's genius."))),
                Task("np_jar", "Fill the cookie jars", "peppermint_cookie", 100, 0.75f, 0.35f, 0.2f, listOf(
                    Line("pip", "Are those… for the elves too?"),
                    Line("mrs_claus", "One each, Pip. ONE."),
                    Line("pip", "*takes two*"))),
                Task("np_ginger", "Build a gingerbread village", "house", 120, 0.45f, 0.42f, 0.22f, listOf(
                    Line("tinsel", "It's the whole North Pole in gingerbread! There's the workshop, the stables…"),
                    Line("mandy", "…and a tiny bakery with a tiny golden retriever out front."),
                    Line("surf", "*sniffs his gingerbread self suspiciously*"))),
                Task("np_cocoa", "Pour the peppermint cocoa", "hot_beverage", 140, 0.8f, 0.72f, 0.18f, listOf(
                    Line("mrs_claus", "Peppermint cocoa with a candy cane stirrer. The reindeer will smell it from the stables."),
                    Line("mrs_claus", "Speaking of which… they've been asking about you."))),
            ), Reward(coins = 250, rubies = 15, items = listOf("chest:2"))),
            Chapter("np3", "The Reindeer Stables", "np_stables", listOf(
                Line("reindeer", "*snorts, stamps, and nuzzles Surf nose to nose*"),
                Line("mrs_claus", "That's {reindeer}, the lead reindeer. And that's the first time I've seen them smile since the storm."),
                Line("mandy", "The stables need some love before the big flight. Surf, ready to help?"),
                Line("surf", "WOOF!"),
            ), listOf(
                Task("np_hay", "Fresh hay for every stall", "ear_of_corn", 110, 0.3f, 0.75f, 0.25f, listOf(
                    Line("reindeer", "*munches happily*"),
                    Line("surf", "*rolls in the hay, emerges as a hay dog*"))),
                Task("np_plates", "Paint the stall nameplates", "paintbrush", 130, 0.5f, 0.3f, 0.3f, listOf(
                    Line("tinsel", "Dasher, Dancer, Prancer, Vixen, Comet, Cupid, Donner, Blitzen… and {reindeer} right in the middle."),
                    Line("mandy", "And one more little plate at the end. It just says SURF."))),
                Task("np_bells", "Polish the sleigh bells", "bell", 150, 0.75f, 0.4f, 0.2f, listOf(
                    Line("bjorn", "Jingle, jingle! You can hear them from my iceberg."),
                    Line("reindeer", "*shakes their harness proudly*"))),
                Task("np_blankets", "Warm blankets", "scarf", 170, 0.7f, 0.75f, 0.25f, listOf(
                    Line("mrs_claus", "Red and green plaid, knitted by the elves. One for every reindeer…"),
                    Line("surf", "*is already wearing one*"))),
                Task("np_practice", "Flying practice", "deer", 200, 0.5f, 0.15f, 0.3f, listOf(
                    Line("hoot", "Whooo's that zooming over the rooftops? {reindeer}, of course!"),
                    Line("mandy", "Look at them go! Surf, no, YOU can't fly. Come back down off that hay bale."))),
            ), Reward(coins = 350, rubies = 20, items = listOf("chest:2"))),
            Chapter("np4", "The Sleigh Launch", "np_launch", listOf(
                Line("santa", "Ho ho ho! Mandy, Surf. I've heard ALL about you. Those peppermint cookies were magnificent."),
                Line("santa", "There's just one thing left before Christmas Eve: getting this old sleigh off the ground."),
                Line("mandy", "Then let's get you flying, Santa."),
            ), listOf(
                Task("np_sleigh", "Polish the sleigh", "sled", 160, 0.5f, 0.68f, 0.35f, listOf(
                    Line("santa", "It hasn't shone like this since 1823!"),
                    Line("surf", "*sees his reflection and barks at it*"))),
                Task("np_sack", "Load the toy sack", "wrapped_gift", 190, 0.32f, 0.6f, 0.22f, listOf(
                    Line("pip", "Toys from the workshop, every one of them checked twice."),
                    Line("tinsel", "And a squeaky toy at the very top. You know who it's for."))),
                Task("np_lanterns", "Light the runway lanterns", "candle", 220, 0.5f, 0.85f, 0.4f, listOf(
                    Line("hoot", "A runway of lights. Even in a blizzard, they'll find their way home."))),
                Task("np_list", "Check the list twice", "love_letter", 250, 0.82f, 0.5f, 0.2f, listOf(
                    Line("santa", "Let's see… Maple Lane… June, Walt, Lily, Max… Surf. Hmm, the cinnamon roll incident…"),
                    Line("surf", "*sits very, very nicely*"),
                    Line("santa", "Nice list! Ho ho ho!"))),
                Task("np_liftoff", "Christmas Eve lift-off!", "sparkles", 300, 0.5f, 0.2f, 0.4f, listOf(
                    Line("santa", "On, {reindeer}! On, Dasher and Dancer! Up, up and away!"),
                    Line("mrs_claus", "There they go… and look, dear. They're flying over Maple Lane first."),
                    Line("mandy", "Merry Christmas, everyone. Surf… I think this is the best Christmas ever."),
                    Line("surf", "*howls a very happy Christmas howl*"),
                    Line("mrs_claus", "Here, dear. A peppermint keepsake cookie for your bakery's case. You've earned it."))),
            ), Reward(coins = 600, rubies = 40, items = listOf("chest:3"))),
        ),
        places = listOf(
            Story.Place("np_workshop", "Elf Workshop", "np_workshop", "hammer_and_wrench", chapter = 0, trip = "northpole"),
            Story.Place("np_kitchen", "Mrs. Claus's Kitchen", "np_kitchen", "peppermint_cookie", chapter = 1, trip = "northpole"),
            Story.Place("np_stables", "Reindeer Stables", "np_stables", "deer", chapter = 2, trip = "northpole"),
            Story.Place("np_launch", "Sleigh Launch", "np_launch", "sled", chapter = 3, trip = "northpole"),
        ),
        map = "northpole", mapTitle = "The North Pole",
        opening = listOf(
            Line("walt", "Mandy! A letter came for you. Sealed with a candy cane… and it smells like peppermint."),
            Line("mandy", "\"Dear Mandy and Surf, the big snowstorm has left the North Pole in a terrible muddle. We could use a baker. Love, Mrs. C.\""),
            Line("walt", "Well, my old seaplane is at the harbour. She hasn't flown north in years, but she'll make it."),
            Line("surf", "*already sitting in the co-pilot seat*"),
            Line("mandy", "Head to Maple Bay Harbour on the map for a seaplane ticket!"),
        ),
        firstArrival = listOf(
            Line("walt", "Hold on to your hats… and your dogs… we're landing!"),
            Line("mandy", "Snow everywhere, Surf. Real North Pole snow!"),
            Line("surf", "*leaps out of the seaplane and disappears into a snow drift*"),
            Line("tinsel", "Hello! Welcome! Sorry about the drifts. Merge things next to them and they'll melt away."),
            Line("mandy", "This is a whole new board, with its own generators. Orders here pay Holiday Cheer to fix up the North Pole."),
        ),
        arrival = listOf(Line("tinsel", "You're back! The elves saved you a spot by the fire.")),
        departure = listOf(Line("walt", "Next stop, Maple Lane! Your bakery missed you.")),
        nameKey = "reindeer",
        namePrompt = "Santa's lead reindeer has been waiting to meet you. What's their name?",
        nameDefault = "Juniper",
        keepsake = "northpole",
        shopName = "Tinsel's Toy Shop", shopArt = "teddy_bear",
        shopLines = listOf(
            Line("tinsel", "Santa's sleigh is ready, so the workshop has spare time... and spare treasure! Trade your Holiday Cheer for anything on the shelves."),
            Line("pip", "Whatever Cheer you still have when the North Pole closes, we'll swap for coins. Nothing goes to waste!"),
        ),
        shop = listOf(
            CheerOffer("coins_s", "Pocket of Coins", "coin", Reward(coins = 150), 40),
            CheerOffer("coins_l", "Sack of Coins", "money_bag", Reward(coins = 500), 120),
            CheerOffer("gems_s", "Gem Sprinkle", "gem_stone", Reward(rubies = 10), 60),
            CheerOffer("gems_l", "Gem Chest", "crown", Reward(rubies = 40), 200),
            CheerOffer("cocoa", "Elf Cocoa (+30 energy)", "hot_beverage", Reward(energy = 30), 40),
            CheerOffer("gift", "Gift Box", "wrapped_gift", Reward(items = listOf("chest:2")), 80),
        ),
    )

    val all: List<TripDef> = listOf(northPole)
    fun byId(id: String): TripDef? = all.firstOrNull { it.id == id }
    fun state(s: GameState, id: String) = s.trips[id] ?: TripState()
    fun cheer(s: GameState, id: String) = state(s, id).cheer
    val places: List<Story.Place> get() = all.flatMap { it.places }
    fun chapters(trip: String) = byId(trip)?.chapters ?: emptyList()

    /** The trip can be visited right now (ticket not counted). */
    fun isOpen(t: TripDef, s: GameState, today: LocalDate): Boolean =
        !state(s, t.id).closed && !today.isAfter(t.closes) && (!today.isBefore(t.opens) || t.openEarly(s))

    /** It's been announced (shown on the map with a teaser) but isn't open yet. */
    fun isComing(t: TripDef, s: GameState, today: LocalDate) =
        !state(s, t.id).closed && !today.isAfter(t.closes) && !isOpen(t, s, today) && !today.isBefore(t.opens.minusDays(30))

    fun tripFrom(location: String) = all.firstOrNull { it.from == location }

    fun name(s: GameState, key: String, fallback: String) = s.names[key]?.trim()?.takeIf { it.isNotEmpty() } ?: fallback

    /** Fills in names the player picked ("{reindeer}"). */
    fun personalize(s: GameState, text: String): String {
        if ('{' !in text) return text
        var t = text
        for (trip in all) trip.nameKey?.let { t = t.replace("{$it}", name(s, it, trip.nameDefault)) }
        return t
    }

    // ---------------------------------------------------------------- boards

    private fun key(at: String) = at.ifEmpty { HOME }

    /** Puts the board for [to] ("" = home) on screen and parks the current one. */
    private fun swap(s: GameState, to: String, rnd: Random): GameState {
        if (s.at == to) return s
        val parked = s.parked + (key(s.at) to ParkedBoard(s.board, s.orders))
        val target = parked[key(to)]
        var ns = s.copy(at = to, parked = parked - key(to))
        ns = if (target != null) ns.copy(board = target.board, orders = target.orders)
        else newBoard(ns, byId(to)!!, rnd)
        return ns
    }

    /** Runs [f] with the bakery board on screen, then goes back to wherever we were. */
    fun atHome(s: GameState, f: (GameState) -> GameState): GameState {
        if (s.at.isEmpty()) return f(s)
        val trip = s.at
        val home = s.parked[HOME] ?: return f(s)
        val visiting = ParkedBoard(s.board, s.orders)
        val h = f(s.copy(at = "", board = home.board, orders = home.orders, parked = s.parked - HOME + (key(trip) to visiting)))
        val back = h.parked[key(trip)] ?: return h
        return h.copy(at = trip, board = back.board, orders = back.orders, parked = h.parked - key(trip) + (HOME to ParkedBoard(h.board, h.orders)))
    }

    /** A fresh board for a trip: its generators in the middle, snow drifts round the edges hiding goodies. */
    private fun newBoard(s: GameState, t: TripDef, rnd: Random): GameState {
        val board = MutableList(BOARD_SIZE) { Cell() }
        var uid = s.nextUid
        t.generators.zip(t.genCells).forEach { (g, rc) -> board[Engine.idx(rc.first, rc.second)] = Cell("gen:$g", uid = uid++) }
        val firsts = t.generators.mapNotNull { Content.generator(it)?.outputs?.firstOrNull()?.first }
        for ((i, c) in firsts.withIndex()) board[Engine.idx(6, 2 + i)] = Cell("$c:1", uid = uid++)
        for ((i, c) in firsts.withIndex()) board[Engine.idx(2, 2 + i)] = Cell("$c:1", uid = uid++)
        val edge = (0 until BOARD_SIZE).filter { val r = it / BOARD_COLS; val c = it % BOARD_COLS; r == 0 || r == BOARD_ROWS - 1 || c == 0 || c == BOARD_COLS - 1 }
        for (i in edge) if (board[i].item == null) board[i] = Cell(t.coverPool.random(rnd), uid = uid++, cover = t.cover, hp = Obstacles.hp(t.cover))
        val gens = t.generators.filter { it !in s.generators }.associateWith { GenState(Content.generator(it)!!.charges) }
        return s.copy(board = board, orders = emptyList(), nextUid = uid, generators = s.generators + gens,
            discovered = s.discovered + firsts.map { "$it:1" })
    }

    // ---------------------------------------------------------------- actions

    fun buyTicket(s: GameState, id: String) =
        s.copy(trips = s.trips + (id to state(s, id).copy(ticket = true)))

    /** Fly to a trip, or home with to = "". */
    fun fly(s: GameState, to: String, today: LocalDate, rnd: Random): Outcome {
        if (to == s.at) return Outcome(s)
        if (to.isNotEmpty()) {
            val t = byId(to) ?: return Outcome(s)
            if (!isOpen(t, s, today)) return Outcome(s, listOf(Fx.Error, Fx.Message("${t.name} isn't open right now.")))
            if (!state(s, to).ticket) return Outcome(s, listOf(Fx.Error, Fx.Message("You need a ${t.vehicle.lowercase()} ticket first.")))
        }
        // Always go via home so only one trip is ever away from its parking spot.
        var ns = if (s.at.isNotEmpty() && to.isNotEmpty()) swap(s, "", rnd) else s
        ns = swap(ns, to, rnd)
        ns = Engine.fillOrders(ns, today, rnd)
        return Outcome(ns, listOf(Fx.Pop))
    }

    /** After a trip's last day: fly home if needed and pack its board away (items become coins). */
    fun closeEnded(s0: GameState, today: LocalDate, rnd: Random): Outcome {
        var s = s0
        val fx = mutableListOf<Fx>()
        for (t in all) {
            val st = state(s, t.id)
            if (st.closed || !today.isAfter(t.closes)) continue
            if (!st.ticket && s.parked[t.id] == null && s.at != t.id) continue
            if (s.at == t.id) s = swap(s, "", rnd)
            fun worth(item: String?) = if (item != null && Content.boardOf(item) == t.id) Content.value(item) else 0
            val board = s.parked[t.id]?.board ?: emptyList()
            val coins = board.sumOf { worth(it.item) } + s.storage.sumOf { worth(it) } + s.pending.sumOf { worth(it) } + st.cheer * t.leftoverCoins
            s = s.copy(parked = s.parked - t.id, coins = s.coins + coins,
                storage = s.storage.map { if (it != null && Content.boardOf(it) == t.id) null else it },
                pending = s.pending.filterNot { Content.boardOf(it) == t.id },
                trips = s.trips + (t.id to st.copy(closed = true, cheer = 0)))
            fx += Fx.Message("${t.name} has closed for the year." + if (coins > 0) " Its items and leftover ${t.currency} were traded for $coins coins." else "")
        }
        return Outcome(s, fx)
    }

    /** Every job done: the trip's shop opens. */
    fun finished(t: TripDef, done: Set<String>) = t.chapters.all { c -> c.tasks.all { it.id in done } }
    fun shopOpen(t: TripDef, s: GameState) = t.shop.isNotEmpty() && finished(t, s.tasksDone) && !state(s, t.id).closed

    /** Spend the trip's currency in its shop. */
    fun buy(s: GameState, tripId: String, offerId: String, today: LocalDate? = null): Outcome {
        val t = byId(tripId) ?: return Outcome(s)
        val o = t.shop.firstOrNull { it.id == offerId } ?: return Outcome(s)
        val st = state(s, tripId)
        if (!shopOpen(t, s) || st.cheer < o.cost) return Outcome(s, listOf(Fx.Error))
        val ns = Engine.grant(s.copy(trips = s.trips + (tripId to st.copy(cheer = st.cheer - o.cost))), o.reward, today)
        return Outcome(ns)
    }

    fun chapterIndex(t: TripDef, done: Set<String>) =
        t.chapters.indexOfFirst { c -> c.tasks.any { it.id !in done } }.let { if (it < 0) t.chapters.size else it }

    fun nextTask(t: TripDef, done: Set<String>): Task? = t.chapters.getOrNull(chapterIndex(t, done))?.tasks?.firstOrNull { it.id !in done }

    fun tripOfTask(taskId: String) = all.firstOrNull { t -> t.chapters.any { c -> c.tasks.any { it.id == taskId } } }

    fun completeTask(s: GameState, taskId: String, today: LocalDate): Outcome {
        val t = tripOfTask(taskId) ?: return Outcome(s)
        val task = nextTask(t, s.tasksDone)?.takeIf { it.id == taskId } ?: return Outcome(s)
        if (!isOpen(t, s, today)) return Outcome(s)
        val st = state(s, t.id)
        if (st.cheer < task.cost) return Outcome(s, listOf(Fx.Error, Fx.Message("You need ${task.cost - st.cheer} more ${t.currency}. Fill some orders here!")))
        var ns = s.copy(tasksDone = s.tasksDone + taskId, trips = s.trips + (t.id to st.copy(cheer = st.cheer - task.cost)))
        val fx = mutableListOf<Fx>()
        val ch = t.chapters.first { c -> c.tasks.any { it.id == taskId } }
        if (ch.tasks.all { it.id in ns.tasksDone }) { ns = Engine.grant(ns, ch.reward); fx += Fx.Granted(ch.reward) }
        if (t.chapters.all { c -> c.tasks.all { it.id in ns.tasksDone } }) ns = ns.copy(keepsakes = ns.keepsakes + Keepsakes.id(t.keepsake, t.opens.year))
        val xo = Engine.addXp(ns, 5)
        return Outcome(xo.state, fx + xo.fx)
    }

    /** Orders on a trip board: its own customers, chains and lines, paying cheer. */
    fun newOrder(s: GameState, t: TripDef, chains: List<String>, rnd: Random): Order {
        val busy = s.orders.map { it.customer }.toSet()
        val who = t.customers.filter { it !in busy }.randomOrNull(rnd) ?: t.customers.random(rnd)
        val range = t.orderLevels[chapterIndex(t, s.tasksDone).coerceAtMost(t.orderLevels.size - 1)]
        val count = if (rnd.nextInt(100) < 35) 2 else 1
        val wants = List(count) {
            val c = Content.chain(chains.random(rnd))!!
            "${c.id}:${rnd.nextInt(range.first, minOf(range.last, c.max) + 1)}"
        }
        val levels = wants.sumOf { Content.level(it) }
        val line = t.orderLines.random(rnd).format(Content.name(wants[0])).replaceFirstChar { it.uppercase() }
        return Order(s.nextUid + rnd.nextLong(1_000_000), who, wants, coins = 0,
            xp = 2 * levels + 2, pts = maxOf(1, levels / 2), line = line, cheer = 2 * levels + 2)
    }
}

/** Keepsake cookies: one for each event finished (every milestone claimed) and each trip finished, kept in a case. */
object Keepsakes {
    data class Def(val kind: String, val name: String, val art: String, val how: String)

    fun id(kind: String, year: Int) = "${kind}_$year"

    val kinds = listOf(
        Def("frosty", "Frosty Holidays", "keepsake_frosty", "Claim every Frosty Holidays milestone"),
        Def("northpole", "The North Pole", "keepsake_northpole", "Finish the North Pole trip"),
        Def("sweetheart", "Sweetheart Days", "keepsake_sweetheart", "Claim every Sweetheart Days milestone"),
        Def("spring", "Spring Bloom", "keepsake_spring", "Claim every Spring Bloom milestone"),
        Def("summer", "Surf's Summer", "keepsake_summer", "Claim every Surf's Summer milestone"),
        Def("spooky", "Spooky Season", "keepsake_spooky", "Claim every Spooky Season milestone"),
        Def("harvest", "Harvest Festival", "keepsake_harvest", "Claim every Harvest Festival milestone"),
    )
    fun def(kind: String) = kinds.firstOrNull { it.kind == kind }

    /** (kind, year) for a keepsake id. */
    fun parse(id: String): Pair<String, Int>? {
        val i = id.lastIndexOf('_'); if (i < 0) return null
        return id.substring(0, i) to (id.substring(i + 1).toIntOrNull() ?: return null)
    }

    /** Gives the running event's keepsake once every milestone is claimed. */
    fun check(s: GameState, today: LocalDate): GameState {
        val ev = Events.byId(s.eventId) ?: return s
        if (ev.milestones.isEmpty() || !ev.milestones.indices.all { it in s.eventClaimed }) return s
        val start = ev.start.atYear(today.year).let { if (it.isAfter(today)) it.minusYears(1) else it }
        val id = id(ev.id, start.year)
        return if (id in s.keepsakes) s else s.copy(keepsakes = s.keepsakes + id)
    }
}
