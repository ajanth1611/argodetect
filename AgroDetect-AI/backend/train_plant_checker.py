from pathlib import Path

import tensorflow as tf

from config import PLANT_CHECKER_MODEL_PATH


DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "plant_nonplant_dataset"
IMG_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 12


def build_binary_cnn() -> tf.keras.Model:
    model = tf.keras.Sequential(
        [
            tf.keras.layers.Input(shape=(224, 224, 3)),
            tf.keras.layers.Conv2D(32, 3, activation="relu"),
            tf.keras.layers.MaxPooling2D(),
            tf.keras.layers.Conv2D(64, 3, activation="relu"),
            tf.keras.layers.MaxPooling2D(),
            tf.keras.layers.Conv2D(128, 3, activation="relu"),
            tf.keras.layers.MaxPooling2D(),
            tf.keras.layers.Flatten(),
            tf.keras.layers.Dropout(0.3),
            tf.keras.layers.Dense(64, activation="relu"),
            tf.keras.layers.Dense(1, activation="sigmoid"),
        ]
    )
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="binary_crossentropy",
        metrics=["accuracy"],
    )
    return model


def main() -> None:
    if not DATA_DIR.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_DIR}")

    train_ds = tf.keras.utils.image_dataset_from_directory(
        DATA_DIR,
        validation_split=0.2,
        subset="training",
        seed=42,
        image_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        label_mode="binary",
    )
    val_ds = tf.keras.utils.image_dataset_from_directory(
        DATA_DIR,
        validation_split=0.2,
        subset="validation",
        seed=42,
        image_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        label_mode="binary",
    )

    expected = ["non_plant", "plant"]
    if train_ds.class_names != expected:
        raise ValueError(
            "For reliable rejection logic, class folders must be named exactly: non_plant and plant"
        )

    autotune = tf.data.AUTOTUNE
    train_ds = train_ds.map(lambda x, y: (x / 255.0, y)).prefetch(buffer_size=autotune)
    val_ds = val_ds.map(lambda x, y: (x / 255.0, y)).prefetch(buffer_size=autotune)

    model = build_binary_cnn()
    PLANT_CHECKER_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    callbacks = [
        tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=3, restore_best_weights=True),
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(PLANT_CHECKER_MODEL_PATH), monitor="val_accuracy", save_best_only=True
        ),
    ]

    model.fit(train_ds, validation_data=val_ds, epochs=EPOCHS, callbacks=callbacks)
    print(f"Saved plant checker model to: {PLANT_CHECKER_MODEL_PATH}")


if __name__ == "__main__":
    main()