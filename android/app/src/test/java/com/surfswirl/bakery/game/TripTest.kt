package com.surfswirl.bakery.game

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate
import kotlin.random.Random

/** Trips: a second board (the North Pole) that must never disturb the bakery board. */
class TripTest {
    private val t0 = 1_800_000_000_000L
    private val dec3 = LocalDate.of(2026, 12, 3)
    private val dec16 = LocalDate.of(2026, 12, 16)
    private val np = Trips.northPole
    private val rnd = Random(3)

    private fun game(day: LocalDate = dec3) = Engine.refresh(Engine.newGame(t0, day, Random(1)), t0, day, Random(1)).state
    private fun frostyDone(s: GameState) = s.copy(eventClaimed = Events.byId("frosty")!!.milestones.indices.toSet())
    private fun arrived(day: LocalDate = dec16): GameState {
        val s = Trips.buyTicket(game(day), "northpole")
        return Trips.fly(s, "northpole", day, rnd).state
    }

    @Test fun contentIsConsistent() {
        for (t in Trips.all) {
            for (g in t.generators) assertEquals(t.id, Content.generator(g)!!.trip)
            for (c in t.customers) assertEquals(c, Content.character(c).id)
            assertEquals(t.chapters.size, t.places.size)
            assertEquals(t.chapters.size, t.orderLevels.size)
            assertNotNull(Keepsakes.def(t.keepsake))
        }
        val ids = (Story.allTasks() + Trips.all.flatMap { t -> t.chapters.flatMap { it.tasks } }).map { it.id }
        assertEquals(ids.size, ids.toSet().size)
        // Trip people never order at the bakery
        assertTrue(Content.customers.none { it.trip != null })
        assertEquals("northpole", Content.boardOf("peppermint:3"))
        assertEquals("", Content.boardOf("bread:3"))
        assertNull(Content.boardOf("chest:1"))
    }

    @Test fun opensEarlyOrOnTheDay() {
        assertFalse(Trips.isOpen(np, game(), dec3))
        assertTrue(Trips.isComing(np, game(), dec3))
        assertTrue(Trips.isOpen(np, frostyDone(game()), dec3))
        assertTrue(Trips.isOpen(np, game(dec16), dec16))
        assertFalse(Trips.isOpen(np, game(dec16), LocalDate.of(2027, 1, 7)))
    }

    @Test fun needsATicketAndKeepsTheBakeryBoard() {
        val home = game(dec16)
        assertEquals("", Trips.fly(home, "northpole", dec16, rnd).state.at)
        val s = arrived()
        assertEquals("northpole", s.at)
        assertEquals(home.board, s.parked[Trips.HOME]!!.board)
        assertEquals(home.orders, s.parked[Trips.HOME]!!.orders)
        // Its own generators, drifts round the edge, orders from North Pole folk paying cheer
        assertEquals("gen:np_workshop", s.board[Engine.idx(4, 1)].item)
        assertEquals("drift", s.board[Engine.idx(0, 0)].cover)
        assertEquals(3, s.orders.size)
        for (o in s.orders) {
            assertTrue(o.customer in np.customers)
            assertTrue(o.cheer > 0)
            assertEquals(0, o.coins)  // trips pay cheer and XP, never coins
            assertTrue(o.xp > 0)
            assertTrue(o.wants.all { Content.boardOf(it) == "northpole" })
        }
        // Fly home and back: both boards exactly as they were
        val back = Trips.fly(s, "", dec16, rnd).state
        assertEquals("", back.at)
        assertEquals(home.board, back.board)
        val again = Trips.fly(back, "northpole", dec16, rnd).state
        assertEquals(s.board, again.board)
    }

    @Test fun cheerPaysForTasks() {
        var s = arrived()
        val o = s.orders.first()
        // Put the wanted items on the board and serve
        val board = s.board.toMutableList()
        o.wants.forEachIndexed { n, w -> board[Engine.idx(3, 1 + n)] = Cell(w, uid = 900L + n) }
        s = Engine.serve(s.copy(board = board), o.id, dec16, rnd).state
        assertEquals(o.cheer, Trips.cheer(s, "northpole"))
        assertEquals(3, s.orders.size)
        // First task: not enough cheer, then enough
        val first = Trips.nextTask(np, s.tasksDone)!!
        val poor = Trips.completeTask(s.copy(trips = mapOf("northpole" to TripState(true, 0))), first.id, dec16)
        assertFalse(first.id in poor.state.tasksDone)
        val rich = Trips.completeTask(s.copy(trips = mapOf("northpole" to TripState(true, 500))), first.id, dec16).state
        assertTrue(first.id in rich.tasksDone)
        assertEquals(500 - first.cost, Trips.cheer(rich, "northpole"))
        // The bakery's story ignores trip tasks
        assertEquals(Story.chapterIndex(s.tasksDone), Story.chapterIndex(rich.tasksDone))
    }

    @Test fun finishingEveryTaskGivesTheKeepsake() {
        var s = arrived().let { it.copy(trips = mapOf("northpole" to TripState(true, 100_000))) }
        while (true) { val t = Trips.nextTask(np, s.tasksDone) ?: break; s = Trips.completeTask(s, t.id, dec16).state }
        assertTrue("northpole_2026" in s.keepsakes)
    }

    @Test fun levellingUpOnATripGivesNoDuplicateGenerators() {
        var s = arrived()
        s = Engine.addXp(s, 10_000).state
        assertTrue(s.pending.none { it == "gen:mixing_bowl" || it == "gen:surf" })
        // A bakery generator waiting in the gift bubble stays there until you're home
        s = s.copy(pending = listOf("gen:flower_pot", "chest:1"))
        assertEquals(listOf("chest:1"), Engine.pendingHere(s))
        s = Engine.placePending(s).state
        assertEquals(listOf("gen:flower_pot"), s.pending)
        assertEquals(s, Engine.placePending(s).state)
    }

    @Test fun refreshOnATripLeavesTheTripBoardAlone() {
        val s = arrived()
        val r = Engine.refresh(s, t0 + 60_000, dec16, rnd).state
        assertEquals("northpole", r.at)
        assertEquals(s.board, r.board)
        assertEquals(s.parked[Trips.HOME]!!.board.mapNotNull { it.item }.count { it == "gen:event_frosty" },
            r.parked[Trips.HOME]!!.board.mapNotNull { it.item }.count { it == "gen:event_frosty" })
    }

    @Test fun shopOpensWhenEverythingIsDone() {
        var s = arrived().let { it.copy(trips = mapOf("northpole" to TripState(true, 100_000))) }
        assertFalse(Trips.shopOpen(np, s))
        assertEquals(s, Trips.buy(s, "northpole", "coins_s").state)
        while (true) { val t = Trips.nextTask(np, s.tasksDone) ?: break; s = Trips.completeTask(s, t.id, dec16).state }
        assertTrue(Trips.shopOpen(np, s))
        s = s.copy(trips = mapOf("northpole" to TripState(true, 200)))
        val coins = s.coins; val gems = s.rubies
        s = Trips.buy(s, "northpole", "coins_s").state
        assertEquals(coins + 150, s.coins); assertEquals(160, Trips.cheer(s, "northpole"))
        s = Trips.buy(s, "northpole", "gems_s").state
        assertEquals(gems + 10, s.rubies); assertEquals(100, Trips.cheer(s, "northpole"))
        // Not enough cheer: nothing happens
        assertEquals(s, Trips.buy(s, "northpole", "gems_l").state)
    }

    @Test fun leftoverCheerBecomesCoinsAtClosing() {
        val s = arrived().let { it.copy(trips = it.trips + ("northpole" to Trips.state(it, "northpole").copy(cheer = 50))) }
        val board = s.board.map { it.copy(item = it.item?.takeIf { i -> i.startsWith("gen:") }) }
        val r = Engine.refresh(s.copy(board = board, storage = List(s.storage.size) { null }, pending = emptyList()),
            t0 + 60_000, LocalDate.of(2027, 1, 7), rnd).state
        assertEquals(0, Trips.cheer(r, "northpole"))
        assertTrue(r.coins >= s.coins + 50 * np.leftoverCoins)
    }

    @Test fun closesAfterTheLastDay() {
        var s = arrived()
        s = s.copy(storage = listOf("peppermint:4", "bread:2", null, null), pending = listOf("toyshop:2", "chest:1"))
        val coins = s.coins
        val jan7 = LocalDate.of(2027, 1, 7)
        val r = Engine.refresh(s, t0 + 60_000, jan7, rnd)
        val c = r.state
        assertEquals("", c.at)
        assertNull(c.parked["northpole"])
        assertNull(c.parked[Trips.HOME])
        assertTrue(Trips.state(c, "northpole").closed)
        assertEquals(listOf(null, "bread:2", null, null), c.storage)
        assertEquals(listOf("chest:1"), c.pending)
        assertTrue(c.coins > coins)
        assertTrue(c.board.none { val it2 = it.item; it2 != null && Content.boardOf(it2) == "northpole" })
        assertEquals(c, Trips.fly(c, "northpole", jan7, rnd).state)
    }

    @Test fun keepsakeForAFinishedEvent() {
        val s = frostyDone(game().copy(eventId = "frosty"))
        assertTrue("frosty_2026" in Keepsakes.check(s, dec3).keepsakes)
        assertTrue("frosty_2026" in Keepsakes.check(s, LocalDate.of(2027, 1, 3)).keepsakes)
        assertTrue(Keepsakes.check(game(), dec3).keepsakes.isEmpty())
    }

    @Test fun savesKeepBothBoards() {
        val s = arrived().copy(names = mapOf("reindeer" to "Pepper"), keepsakes = setOf("frosty_2026"))
        val back = com.surfswirl.bakery.data.SaveCodec.decode(com.surfswirl.bakery.data.SaveCodec.encode(s))
        assertEquals(s, back)
        // An old save (before trips) loads with the bakery on screen
        val old = com.surfswirl.bakery.data.SaveCodec.decode("{\"coins\": 5}")
        assertEquals("", old.at)
        assertTrue(old.parked.isEmpty())
    }

    @Test fun reindeerName() {
        val s = game()
        assertEquals("Hi Juniper", Trips.personalize(s, "Hi {reindeer}"))
        assertEquals("Hi Pepper", Trips.personalize(s.copy(names = mapOf("reindeer" to "Pepper")), "Hi {reindeer}"))
    }
}
