# External baseline K7 (D70): Crawljax 5.2.3 runner. Build stage: Maven + JDK 17; run stage: Selenium's Chrome image
# (Chrome, a matching chromedriver and a JRE). Pin the run image by digest when building for counted runs (README).
FROM maven:3.9-eclipse-temurin-17 AS build
WORKDIR /b
COPY pom.xml .
RUN mvn -q -B dependency:go-offline
COPY src src
RUN mvn -q -B package -DskipTests

FROM selenium/standalone-chrome:latest
USER root
COPY --from=build /b/target/crawljax-baseline-1.0.jar /opt/crawljax-baseline.jar
ENTRYPOINT ["java", "-jar", "/opt/crawljax-baseline.jar"]
