package io.github.jarvissketchui.heimtraining

import androidx.credentials.exceptions.GetCredentialCancellationException
import androidx.credentials.exceptions.GetCredentialException
import androidx.credentials.exceptions.GetCredentialInterruptedException
import androidx.credentials.exceptions.GetCredentialProviderConfigurationException
import androidx.credentials.exceptions.GetCredentialUnknownException
import androidx.credentials.exceptions.GetCredentialUnsupportedException
import androidx.credentials.exceptions.NoCredentialException
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class GoogleTest {
    private fun code(e: GetCredentialException) = GooglePlugin.fehler(e).first

    @Test fun abbruchIstKeinFehler() { assertEquals("abbruch", code(GetCredentialCancellationException("activity is cancelled by the user."))); assertEquals("abbruch", code(GetCredentialCancellationException())) }

    @Test fun keinKontoUndNichtEingerichtet() {
        assertEquals("konto", code(NoCredentialException("No credentials available"))); assertTrue(GooglePlugin.fehler(NoCredentialException()).second.contains("kein Google-Konto"))
        assertEquals("einrichten", code(NoCredentialException("[28444] Developer console is not set up correctly.")))
        assertEquals("einrichten", code(GetCredentialUnknownException("[28444] Developer console is not set up correctly.")))
        assertEquals("einrichten", code(GetCredentialCancellationException("[16] Account reauth failed.")))
    }

    @Test fun alleAnderen() {
        assertEquals("fehlt", code(GetCredentialProviderConfigurationException("x"))); assertEquals("fehlt", code(GetCredentialUnsupportedException("x")))
        assertEquals("fehler", code(GetCredentialInterruptedException("x"))); assertEquals("fehler", code(GetCredentialUnknownException("geheim 123")))
        // was Android meldet, steht nie im Text für den Nutzer
        for (e in listOf(GetCredentialUnknownException("geheim 123"), GetCredentialInterruptedException("geheim 123"), NoCredentialException("geheim 123"))) assertFalse(GooglePlugin.fehler(e).second.contains("geheim"))
    }
}
