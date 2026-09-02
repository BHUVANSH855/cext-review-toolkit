from setuptools import Extension, setup


setup(
    name="simple-extension",
    ext_modules=[
        Extension(
            "hello",
            sources=["hello.c"],
        )
    ],
)
