# External baseline K7 (D70, D70a): Crawljax 5.2.3 runner on Selenium's Chrome image (Chrome, a matching chromedriver
# and a JRE), pinned by digest (pulled 29 Nov 2026). The jar is built first with Maven in a container whose local
# repository is a named volume, so dependency downloads survive an interrupted build (see README, "Build"):
#   docker run --rm -v wt-m2:/root/.m2 -v "$PWD":/b -w /b maven:3.9-eclipse-temurin-17 mvn -B -q package -DskipTests -Djavacpp.platform=linux-x86_64
FROM selenium/standalone-chrome@sha256:fbce10ba3f369aa6d3c122a4cab9b7e72af2e80ac45f5e6c306f05b2ff83e270
USER root
COPY target/crawljax-baseline-1.0.jar /opt/crawljax-baseline.jar
ENTRYPOINT ["java", "-jar", "/opt/crawljax-baseline.jar"]
