package io.github.jarvissketchui.heimtraining

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotEquals
import org.junit.Test

class AboTest {
    @Test fun kontoCodeVerraetNichts() { val a = AboPlugin.kontoCode("u1"); assertEquals(64, a.length); assertEquals(a, AboPlugin.kontoCode("u1")); assertNotEquals(a, AboPlugin.kontoCode("u2")); assertEquals(false, a.contains("u1")) }
}
