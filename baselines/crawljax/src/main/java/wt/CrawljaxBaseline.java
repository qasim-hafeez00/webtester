package wt;

import com.crawljax.browser.EmbeddedBrowser;
import com.crawljax.browser.EmbeddedBrowser.BrowserType;
import com.crawljax.browser.WebDriverBackedEmbeddedBrowser;
import com.crawljax.core.CrawlSession;
import com.crawljax.core.CrawljaxRunner;
import com.crawljax.core.ExitNotifier.ExitStatus;
import com.crawljax.core.configuration.BrowserConfiguration;
import com.crawljax.core.configuration.CrawlRules.FormFillMode;
import com.crawljax.core.configuration.CrawljaxConfiguration;
import com.crawljax.core.configuration.CrawljaxConfiguration.CrawljaxConfigurationBuilder;
import com.crawljax.core.plugin.PostCrawlingPlugin;
import com.google.common.collect.ImmutableSortedSet;
import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import javax.inject.Provider;
import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeDriverService;
import org.openqa.selenium.chrome.ChromeOptions;

/**
 * External baseline K7 (D70): Crawljax 5.2.3 against one of our subject apps at the B0 budget (N browsers, a wall-clock
 * cap). Crawljax explores with its own default strategy (click default elements, random form input); it has no
 * functional oracle, so faults are counted only from implicit signals (5xx, page and console errors) that the
 * injecting proxy logs, and exposure from the injected faults' markers (same injected.js as our harness).
 *
 * Our adaptations, all outside Crawljax's crawl logic: (1) a browser provider that starts headless Chrome through the
 * proxy, including loopback addresses (Crawljax's builder lets Chrome bypass the proxy for 127.0.0.1), with the
 * image's own chromedriver instead of a run-time download; (2) each browser logs in after it starts with the
 * account of its slot (roles alternate, as for our workers); (3) logout and run-breaking controls are not clicked;
 * (4) D70c: the page source Crawljax parses for its state comparison has undeclared attribute prefixes renamed
 * (BookStack's components use attributes such as {@code option:dropdown-search:url}, which Crawljax's XML serializer
 * rejects as an undeclared namespace, ending the crawl at its first state). Only Crawljax's copy of the HTML changes;
 * the live page, its scripts and the events Crawljax fires are untouched.
 *
 * Usage: java -jar crawljax-baseline.jar config.json  (see run_crawljax.py, which writes the config)
 */
public final class CrawljaxBaseline {

    public static void main(String[] args) throws Exception {
        JsonObject cfg = JsonParser.parseString(Files.readString(Path.of(args[0]), StandardCharsets.UTF_8)).getAsJsonObject();
        String url = cfg.get("url").getAsString();
        int browsers = cfg.get("browsers").getAsInt();
        int minutes = cfg.get("minutes").getAsInt();
        String proxyHost = cfg.get("proxy_host").getAsString();
        int proxyPort = cfg.get("proxy_port").getAsInt();
        File out = new File(cfg.get("out_dir").getAsString());
        out.mkdirs();
        JsonArray accounts = cfg.getAsJsonArray("accounts");
        AtomicInteger slot = new AtomicInteger(0);

        Provider<EmbeddedBrowser> provider = () -> {
            ChromeOptions o = new ChromeOptions();
            o.addArguments("--headless=new", "--no-sandbox", "--disable-dev-shm-usage", "--window-size=1200,890",
                    "--remote-allow-origins=*", "--proxy-server=http://" + proxyHost + ":" + proxyPort,
                    "--proxy-bypass-list=<-loopback>");
            ChromeDriverService svc = new ChromeDriverService.Builder()
                    .usingDriverExecutable(new File(cfg.get("chromedriver").getAsString())).build();
            ChromeDriver driver = new SourceSafeChromeDriver(svc, o);
            driver.manage().timeouts().pageLoadTimeout(Duration.ofSeconds(60));
            int i = slot.getAndIncrement();
            if (accounts.size() > 0) {
                login(driver, cfg.get("base").getAsString(), accounts.get(i % accounts.size()).getAsJsonObject(), i);
            }
            return WebDriverBackedEmbeddedBrowser.withDriver(driver, ImmutableSortedSet.of(),
                    cfg.get("wait_event_ms").getAsLong(), cfg.get("wait_reload_ms").getAsLong());
        };

        CrawljaxConfigurationBuilder b = CrawljaxConfiguration.builderFor(url);
        b.setBrowserConfig(new BrowserConfiguration(BrowserType.CHROME_HEADLESS, browsers, provider));
        b.setMaximumRunTime(minutes, TimeUnit.MINUTES);
        b.setUnlimitedCrawlDepth();
        b.setUnlimitedStates();
        b.setOutputDirectory(out);
        b.crawlRules().clickDefaultElements();
        b.crawlRules().setFormFillMode(FormFillMode.RANDOM);
        b.crawlRules().crawlFrames(false);
        for (com.google.gson.JsonElement t : cfg.getAsJsonArray("avoid_text")) {
            b.crawlRules().dontClick("a").withText(t.getAsString());
            b.crawlRules().dontClick("button").withText(t.getAsString());
        }
        long t0 = System.currentTimeMillis();
        b.addPlugin((PostCrawlingPlugin) (CrawlSession session, ExitStatus exit) -> {
            Map<String, Object> s = new LinkedHashMap<>();
            s.put("tool", "crawljax 5.2.3");
            s.put("exit", String.valueOf(exit));
            s.put("states", session.getStateFlowGraph().getNumberOfStates());
            s.put("edges", session.getStateFlowGraph().getAllEdges().size());
            s.put("minutes", (System.currentTimeMillis() - t0) / 60000.0);
            List<String> urls = new java.util.ArrayList<>();
            session.getStateFlowGraph().getAllStates().forEach(v -> urls.add(v.getUrl()));
            s.put("state_urls", urls);
            Gson g = new GsonBuilder().setPrettyPrinting().create();
            try {
                Files.writeString(out.toPath().resolve("crawljax_summary.json"), g.toJson(s), StandardCharsets.UTF_8);
            } catch (Exception e) {
                throw new RuntimeException(e);
            }
        });
        new CrawljaxRunner(b.build()).call();
    }

    /** D70c: a ChromeDriver whose page source has attribute names with an undeclared prefix (anything but xmlns,
     * xml, xlink) renamed from {@code a:b} to {@code a__b}, inside tags only. */
    static final class SourceSafeChromeDriver extends ChromeDriver {
        private static final Pattern TAG = Pattern.compile("<[a-zA-Z][^<>]*>");
        private static final Pattern ATTR = Pattern.compile(
                "(\\s)(?!xmlns|xml:|xlink:)([a-zA-Z_][\\w.-]*):([\\w:.-]+)(?=\\s*=|\\s|/?>)");

        SourceSafeChromeDriver(ChromeDriverService svc, ChromeOptions o) {
            super(svc, o);
        }

        @Override
        public String getPageSource() {
            return sanitize(super.getPageSource());
        }

        static String sanitize(String html) {
            if (html == null || html.indexOf(':') < 0) {
                return html;
            }
            Matcher m = TAG.matcher(html);
            StringBuilder sb = new StringBuilder(html.length());
            while (m.find()) {
                Matcher a = ATTR.matcher(m.group());
                String fixed = a.replaceAll(r -> Matcher.quoteReplacement(
                        r.group(1) + r.group(2) + "__" + r.group(3).replace(":", "__")));
                m.appendReplacement(sb, Matcher.quoteReplacement(fixed));
            }
            m.appendTail(sb);
            return sb.toString();
        }
    }

    /** Log in with the account's recipe: field labels (placeholder or label text) and a submit button text. */
    static void login(WebDriver d, String base, JsonObject acc, int slot) {
        try {
            JsonObject login = acc.getAsJsonObject("login");
            d.get(base + login.get("path").getAsString());
            Thread.sleep(1500);
            for (Map.Entry<String, com.google.gson.JsonElement> f : login.getAsJsonObject("fields").entrySet()) {
                WebElement el = findField(d, f.getKey());
                el.clear();
                el.sendKeys(f.getValue().getAsString());
            }
            String sub = login.get("submit").getAsString().toLowerCase();
            String lc = "translate(normalize-space(.),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz')";
            WebElement btn = d.findElement(By.xpath("//button[contains(" + lc + ",'" + sub + "')]"
                    + " | //input[@type='submit' and contains(translate(@value,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'" + sub + "')]"));
            btn.click();
            Thread.sleep(2500);
            System.out.println("[baseline] browser " + slot + " logged in as " + acc.get("email").getAsString() + " -> " + d.getCurrentUrl());
            if (acc.has("start")) {
                d.get(base + acc.get("start").getAsString());
            }
        } catch (Exception e) {
            System.out.println("[baseline] browser " + slot + " login failed: " + e);
        }
    }

    static WebElement findField(WebDriver d, String label) {
        List<WebElement> byPh = d.findElements(By.xpath("//input[@placeholder=\"" + label + "\" or contains(@placeholder,\"" + label + "\")]"));
        if (!byPh.isEmpty()) return byPh.get(0);
        List<WebElement> labels = d.findElements(By.xpath("//label[contains(normalize-space(.),\"" + label + "\")]"));
        for (WebElement l : labels) {
            String id = l.getAttribute("for");
            if (id != null && !id.isEmpty()) {
                List<WebElement> el = d.findElements(By.id(id));
                if (!el.isEmpty() && el.get(0).isDisplayed()) return el.get(0);
            }
            List<WebElement> next = l.findElements(By.xpath("following::input[1]"));
            if (!next.isEmpty()) return next.get(0);
        }
        throw new IllegalStateException("no field for label " + label);
    }
}
