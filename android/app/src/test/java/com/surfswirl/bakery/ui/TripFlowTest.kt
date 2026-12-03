package com.surfswirl.bakery.ui

import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onAllNodesWithContentDescription
import androidx.compose.ui.test.onFirst
import androidx.compose.ui.test.performTextReplacement
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.surfswirl.bakery.MainActivity
import com.surfswirl.bakery.data.SaveCodec
import com.surfswirl.bakery.game.Engine
import com.surfswirl.bakery.game.Events
import com.surfswirl.bakery.game.Story
import com.surfswirl.bakery.game.TripState
import com.surfswirl.bakery.game.Trips
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.BeforeClass
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.time.LocalDate
import kotlin.random.Random

/**
 * The North Pole trip: the letter once Frosty is finished, the harbour, flying north, naming the reindeer,
 * the North Pole board and map, every place, flying home, and the keepsake case.
 */
@RunWith(AndroidJUnit4::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [34], qualifiers = "w412dp-h915dp-xxhdpi")
class TripFlowTest {
    companion object {
        val day: LocalDate = LocalDate.of(2026, 12, 6)
        @JvmStatic @BeforeClass fun clock() {
            GameViewModel.testToday = { day }
            GameViewModel.testSeed = 5
        }
    }

    @get:org.junit.Rule val rule = createAndroidComposeRule<MainActivity>()

    private fun closeAll() = rule.runOnUiThread { while (rule.vm().ui.value.dialogs.isNotEmpty()) rule.vm().closeDialog() }

    @Test fun flyToTheNorthPole() {
        rule.waitDesc("Dialogue"); rule.finishDialogue()
        val ev = Events.byId("frosty")!!
        val base = Engine.newGame(System.currentTimeMillis(), day, Random(2))
        val s = base.copy(tasksDone = Story.chapters[0].tasks.map { it.id }.toSet(), coins = 2000, level = 12, seenStory = setOf("intro", "event_intro_frosty_2026"),
            tutorial = 5, lastDaily = day.toString(), eventId = "frosty", eventPts = 900, eventClaimed = ev.milestones.indices.toSet(),
            eventDecor = ev.decor.indices.map { ev.decorId(it) }.toSet())
        assertTrue(rule.vm().importSave(SaveCodec.encode(s)))
        // Finishing the cottage early: a keepsake cookie, and Walt's letter from the North Pole
        rule.waitText("Keepsake cookie")
        rule.mainClock.advanceTimeBy(1500)
        rule.shot("trip-0-keepsake")
        rule.tapDesc("Collect")
        rule.waitDesc("Dialogue")
        rule.shot("trip-1-letter")
        rule.finishDialogue()
        closeAll()

        // The harbour is out of the fog with a seaplane
        rule.vm().go(Screen.BAKERY)
        rule.waitDesc("Location Maple Bay Harbour")
        rule.mainClock.advanceTimeBy(1500)
        rule.shot("trip-2-map")
        rule.tapDesc("Location Maple Bay Harbour")
        rule.waitDesc("Get a ticket")
        rule.shot("trip-3-harbour")
        // (the ticket is paid with puzzles; PuzzleFlowTest covers those)
        rule.runOnUiThread { rule.vm().closeDialog() }
        assertTrue(rule.vm().importSave(SaveCodec.encode(rule.vm().state.value.let { it.copy(trips = it.trips + ("northpole" to TripState(ticket = true))) })))
        closeAll()
        rule.vm().go(Screen.BAKERY)
        rule.tapDesc("Location Maple Bay Harbour")
        rule.waitDesc("Fly to The North Pole")
        rule.mainClock.autoAdvance = false
        rule.runOnUiThread { rule.vm().fly("northpole") }
        rule.mainClock.advanceTimeBy(1300)
        rule.shot("trip-4-flying")
        rule.mainClock.advanceTimeBy(2000)
        rule.mainClock.autoAdvance = true
        rule.waitDesc("Dialogue")
        rule.shot("trip-5-arrival")
        rule.finishDialogue()  // arrival
        rule.finishDialogue()  // the workshop's intro
        rule.waitDesc("Reindeer name")
        rule.onAllNodesWithContentDescription("Reindeer name").onFirst().performTextReplacement("Pepper")
        rule.shot("trip-6-name")
        rule.tapDesc("That's their name!")
        assertEquals("Pepper", rule.vm().state.value.names["reindeer"])
        assertEquals("northpole", rule.vm().state.value.at)
        rule.mainClock.advanceTimeBy(1500)
        rule.shot("trip-7-board")

        // The North Pole's own map and the workshop
        rule.tapDesc("Map")
        rule.waitDesc("Location Elf Workshop")
        rule.mainClock.advanceTimeBy(1500)
        rule.shot("trip-8-np-map")
        rule.tapDesc("Location Elf Workshop")
        rule.waitText("Light the workshop lamps")
        rule.mainClock.advanceTimeBy(1500)
        rule.shot("trip-9-workshop")

        // Everything done: each place, then the lift-off story and the peppermint keepsake
        val all = Trips.northPole.chapters.flatMap { c -> c.tasks.map { it.id } }
        val st = rule.vm().state.value
        assertTrue(rule.vm().importSave(SaveCodec.encode(st.copy(tasksDone = st.tasksDone + all.dropLast(1),
            trips = st.trips + ("northpole" to TripState(ticket = true, cheer = 400))))))
        closeAll()
        for (p in Trips.northPole.places.dropLast(1)) {
            rule.vm().openPlace(p.id)
            rule.waitText(Trips.northPole.chapters[p.chapter].title)
            rule.mainClock.advanceTimeBy(1500)
            rule.shot("trip-10-${p.id}")
        }
        rule.vm().openPlace("np_launch")
        rule.waitDesc("Do it!")
        rule.tapDesc("Do it!")
        rule.waitText("Pepper")
        rule.shot("trip-11-liftoff-story")
        rule.finishDialogue()
        rule.waitText("Keepsake cookie")
        rule.tapDesc("Collect")
        closeAll()
        rule.mainClock.advanceTimeBy(2500)
        rule.shot("trip-12-launch-done")
        assertTrue("northpole_2026" in rule.vm().state.value.keepsakes)

        // Everything done: Tinsel's toy shop opens on the map (cheer for coins and gems)
        rule.vm().go(Screen.BAKERY)
        rule.tapDesc("Location Tinsel's Toy Shop")
        rule.finishDialogue()
        rule.waitDesc("Buy Pocket of Coins")
        rule.mainClock.advanceTimeBy(1000)
        rule.shot("trip-12b-toy-shop")
        val coins = rule.vm().state.value.coins
        rule.tapDesc("Buy Pocket of Coins")
        rule.waitText("Pocket of Coins")
        assertEquals(coins + 150, rule.vm().state.value.coins)
        closeAll()

        // Fly home from the dock; the bakery board is just as it was
        rule.vm().go(Screen.BAKERY)
        rule.tapDesc("Location Fly home")
        rule.mainClock.advanceTimeBy(3500)
        closeAll()
        assertEquals("", rule.vm().state.value.at)
        // The case opens from the bakery's card (on top of the card, not behind it)
        rule.vm().go(Screen.BAKERY)
        rule.tapDesc("Location Surf & Swirl Bakery")
        rule.waitDesc("Keepsake case")
        rule.tapDesc("Keepsake case")
        rule.waitText("collected")
        rule.mainClock.advanceTimeBy(1000)
        rule.shot("trip-13-keepsake-case")
        closeAll()
        // ...and the case stands in the bakery itself, with the cookies on its shelves
        rule.vm().openPlace("bakery")
        rule.waitDesc("Scene inside")
        rule.mainClock.advanceTimeBy(1500)
        rule.shot("trip-14-bakery-case")
    }
}
