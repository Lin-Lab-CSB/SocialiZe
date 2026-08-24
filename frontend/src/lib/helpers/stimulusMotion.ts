type DotPosition = {
    x: number;
    y: number;
    angle: number;
};

type LissajousConfig = {
    a: number;
    b: number;
    xFrequency: number;
    yFrequency: number;
};

const LISSAJOUS_DELTA = Math.PI / 2;
const ARC_LENGTH_SAMPLES = 16;
const ARC_LENGTH_TOLERANCE_PX = 0.0001;

function safeNumber(value: number, fallback = 0): number {
    return Number.isFinite(value) ? value : fallback;
}

export function elapsedSeconds(previousTimeMs: number, currentTimeMs: number): number {
    const elapsedMs = currentTimeMs - previousTimeMs;
    return Math.max(0, safeNumber(elapsedMs) / 1000);
}

export function isCircularStepValid(speedPxPerSecond: number, intervalSeconds: number, radiusPx: number): boolean {
    const stepDistancePx = Math.max(0, safeNumber(speedPxPerSecond) * safeNumber(intervalSeconds));
    const diameterPx = 2 * Math.max(0, safeNumber(radiusPx));

    return diameterPx > 0 && stepDistancePx <= diameterPx;
}

export function circularAngleStepRadians(speedPxPerSecond: number, intervalSeconds: number, radiusPx: number): number {
    const safeRadiusPx = Math.max(0, safeNumber(radiusPx));
    const stepDistancePx = Math.max(0, safeNumber(speedPxPerSecond) * safeNumber(intervalSeconds));

    if (!isCircularStepValid(speedPxPerSecond, intervalSeconds, safeRadiusPx)) {
        return 0;
    }

    return 2 * Math.asin(stepDistancePx / (2 * safeRadiusPx));
}

export function pointOnLissajous(
    angle: number,
    config: LissajousConfig,
    centerX: number,
    centerY: number,
): DotPosition {
    const safeAngle = safeNumber(angle);
    const xAmplitude = Math.max(0, safeNumber(config.a));
    const yAmplitude = Math.max(0, safeNumber(config.b));
    const xFrequency = safeNumber(config.xFrequency);
    const yFrequency = safeNumber(config.yFrequency);

    return {
        x: safeNumber(centerX) + xAmplitude * Math.sin(xFrequency * safeAngle + LISSAJOUS_DELTA),
        y: safeNumber(centerY) + yAmplitude * Math.sin(yFrequency * safeAngle),
        angle: safeAngle,
    };
}

function lissajousSpeedPerRadian(angle: number, config: LissajousConfig): number {
    const xDerivative = safeNumber(config.a) * safeNumber(config.xFrequency) * Math.cos(safeNumber(config.xFrequency) * angle + LISSAJOUS_DELTA);
    const yDerivative = safeNumber(config.b) * safeNumber(config.yFrequency) * Math.cos(safeNumber(config.yFrequency) * angle);

    return Math.hypot(xDerivative, yDerivative);
}

function lissajousArcLength(startAngle: number, endAngle: number, config: LissajousConfig): number {
    const interval = endAngle - startAngle;
    const step = interval / ARC_LENGTH_SAMPLES;
    let sum = lissajousSpeedPerRadian(startAngle, config) + lissajousSpeedPerRadian(endAngle, config);

    for (let sample = 1; sample < ARC_LENGTH_SAMPLES; sample++) {
        const weight = sample % 2 === 0 ? 2 : 4;
        sum += weight * lissajousSpeedPerRadian(startAngle + sample * step, config);
    }

    return Math.abs(interval) * sum / (3 * ARC_LENGTH_SAMPLES);
}

function ellipseSpeedPerRadian(angle: number, radiusX: number, radiusY: number): number {
    return Math.hypot(
        safeNumber(radiusX) * Math.sin(angle),
        safeNumber(radiusY) * Math.cos(angle),
    );
}

function ellipseArcLength(startAngle: number, endAngle: number, radiusX: number, radiusY: number): number {
    const interval = endAngle - startAngle;
    const step = interval / ARC_LENGTH_SAMPLES;
    let sum = ellipseSpeedPerRadian(startAngle, radiusX, radiusY) + ellipseSpeedPerRadian(endAngle, radiusX, radiusY);

    for (let sample = 1; sample < ARC_LENGTH_SAMPLES; sample++) {
        const weight = sample % 2 === 0 ? 2 : 4;
        sum += weight * ellipseSpeedPerRadian(startAngle + sample * step, radiusX, radiusY);
    }

    return Math.abs(interval) * sum / (3 * ARC_LENGTH_SAMPLES);
}

export function advanceEllipseByDistance(
    angle: number,
    distancePx: number,
    direction: 1 | -1,
    radiusX: number,
    radiusY: number,
    centerX: number,
    centerY: number,
): DotPosition {
    const targetDistancePx = Math.max(0, safeNumber(distancePx));
    const stepDirection = direction === -1 ? -1 : 1;
    const startAngle = safeNumber(angle);
    const safeRadiusX = Math.max(0, safeNumber(radiusX));
    const safeRadiusY = Math.max(0, safeNumber(radiusY));
    const maximumSpeedPerRadian = Math.max(safeRadiusX, safeRadiusY);

    const pointAtAngle = (resolvedAngle: number): DotPosition => ({
        x: safeNumber(centerX) + safeRadiusX * Math.cos(resolvedAngle),
        y: safeNumber(centerY) + safeRadiusY * Math.sin(resolvedAngle),
        angle: resolvedAngle,
    });

    if (targetDistancePx === 0 || maximumSpeedPerRadian === 0) {
        return pointAtAngle(startAngle);
    }

    let low = 0;
    let high = Math.max(targetDistancePx / maximumSpeedPerRadian, 0.01);
    while (ellipseArcLength(startAngle, startAngle + stepDirection * high, safeRadiusX, safeRadiusY) < targetDistancePx) {
        high *= 2;
    }

    for (let iteration = 0; iteration < 32; iteration++) {
        const middle = (low + high) / 2;
        const distance = ellipseArcLength(startAngle, startAngle + stepDirection * middle, safeRadiusX, safeRadiusY);

        if (Math.abs(distance - targetDistancePx) <= ARC_LENGTH_TOLERANCE_PX) {
            return pointAtAngle(startAngle + stepDirection * middle);
        }

        if (distance < targetDistancePx) {
            low = middle;
        } else {
            high = middle;
        }
    }

    return pointAtAngle(startAngle + stepDirection * ((low + high) / 2));
}

export function advanceLissajousByDistance(
    angle: number,
    distancePx: number,
    direction: 1 | -1,
    config: LissajousConfig,
    centerX: number,
    centerY: number,
): DotPosition {
    const targetDistancePx = Math.max(0, safeNumber(distancePx));
    const stepDirection = direction === -1 ? -1 : 1;
    const startAngle = safeNumber(angle);

    if (targetDistancePx === 0) {
        return pointOnLissajous(startAngle, config, centerX, centerY);
    }

    const maximumSpeedPerRadian = Math.hypot(
        Math.abs(safeNumber(config.a) * safeNumber(config.xFrequency)),
        Math.abs(safeNumber(config.b) * safeNumber(config.yFrequency)),
    );

    if (maximumSpeedPerRadian === 0) {
        return pointOnLissajous(startAngle, config, centerX, centerY);
    }

    const minimumAngle = targetDistancePx / maximumSpeedPerRadian;
    let low = 0;
    let high = Math.max(minimumAngle, 0.01);

    while (lissajousArcLength(startAngle, startAngle + stepDirection * high, config) < targetDistancePx) {
        high *= 2;
    }

    for (let iteration = 0; iteration < 32; iteration++) {
        const middle = (low + high) / 2;
        const distance = lissajousArcLength(startAngle, startAngle + stepDirection * middle, config);

        if (Math.abs(distance - targetDistancePx) <= ARC_LENGTH_TOLERANCE_PX) {
            return pointOnLissajous(startAngle + stepDirection * middle, config, centerX, centerY);
        }

        if (distance < targetDistancePx) {
            low = middle;
        } else {
            high = middle;
        }
    }

    return pointOnLissajous(startAngle + stepDirection * ((low + high) / 2), config, centerX, centerY);
}