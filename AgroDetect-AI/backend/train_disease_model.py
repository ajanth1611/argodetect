import json
from pathlib import Path

import tensorflow as tf

from config import DISEASE_CLASSES_PATH, DISEASE_MODEL_PATH


DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "disease_dataset"
IMG_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 20


def build_cnn(num_classes: int) -> tf.keras.Model:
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
            tf.keras.layers.Dense(128, activation="relu"),
            tf.keras.layers.Dense(num_classes, activation="softmax"),
        ]
    )
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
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
    )
    val_ds = tf.keras.utils.image_dataset_from_directory(
        DATA_DIR,
        validation_split=0.2,
        subset="validation",
        seed=42,
        image_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
    )

    class_names = train_ds.class_names
    autotune = tf.data.AUTOTUNE
    train_ds = train_ds.map(lambda x, y: (x / 255.0, y)).prefetch(buffer_size=autotune)
    val_ds = val_ds.map(lambda x, y: (x / 255.0, y)).prefetch(buffer_size=autotune)

    model = build_cnn(num_classes=len(class_names))

    DISEASE_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    callbacks = [
        tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=4, restore_best_weights=True),
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(DISEASE_MODEL_PATH), monitor="val_accuracy", save_best_only=True
        ),
    ]

    model.fit(train_ds, validation_data=val_ds, epochs=EPOCHS, callbacks=callbacks)

    DISEASE_CLASSES_PATH.write_text(json.dumps(class_names, indent=2), encoding="utf-8")
    print(f"Saved disease model to: {DISEASE_MODEL_PATH}")
    print(f"Saved class labels to: {DISEASE_CLASSES_PATH}")


if __name__ == "__main__":
    main()